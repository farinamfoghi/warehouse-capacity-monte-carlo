"""Run and export the complete deterministic and paired risk studies."""
import argparse
import json
import numpy as np
import pandas as pd
from .capacity_model import STAGES, CLASSES, LIMITS, stage_capacity
from .data_validation import validate
from .inputs import ROOT, array_by, load_inputs
from .monte_carlo import run_risk, risk_summary
from .optimization import evaluate_options
from .sensitivity import sensitivity, decision_switches, price_break_even


def historical_diagnostics(inputs):
    history=inputs.tables['historical_orders_weekly'].copy()
    history['net']=history.released_qty-history.canceled_qty
    total=history.groupby('week_start',sort=True).sum(numeric_only=True)
    bulky=history[history.order_class.eq('Bulky')].set_index('week_start')
    mix=(bulky.net+bulky.starting_backlog_qty)/(total.net+total.starting_backlog_qty)
    labor=array_by(inputs.tables['labor_by_stage_week'],'stage',STAGES,['productive_hours','overtime_hours'])
    physical=array_by(inputs.tables['facility_limits'],'stage',STAGES,LIMITS)
    rows=[]
    for idx, (week, totals) in enumerate(total.iterrows()):
        cap,people=stage_capacity(labor[idx,:,0]*60,physical[idx],inputs.times,mix.loc[week])
        for j, stage in enumerate(STAGES):
            effective=float((inputs.times@np.array([1-mix.loc[week],mix.loc[week]]))[j])
            rows.append(dict(week_start=week,stage=stage,throughput=int(totals.completed_internal_qty),
                 net_demand=int(totals.net),due_service=totals.due_week_completed_qty/totals.net,
                 backlog=int(totals.ending_backlog_qty),capacity=cap[j],labor_capacity=people[j],bulky_share=mix.loc[week],
                 active_minutes_per_order=effective,physical_loss=int(people[j]-cap[j]),overtime_hours=labor[idx,j,1],
                 productive_hours=labor[idx,j,0],bottleneck=STAGES[int(np.argmin(cap))]))
    return pd.DataFrame(rows)


def main(runs):
    inputs=load_inputs()
    processed=ROOT/'data/processed'
    scenario_dir=ROOT/'data/scenarios'
    processed.mkdir(parents=True,exist_ok=True)
    scenario_dir.mkdir(parents=True,exist_ok=True)
    (processed/'data_validation.json').write_text(json.dumps(validate(),indent=2))
    inputs.forecast_scores.to_csv(processed/'forecast_scores.csv',index=False)
    inputs.forecast_errors.to_csv(processed/'forecast_rolling_origins.csv',index=False)
    historical_diagnostics(inputs).to_csv(processed/'historical_capacity.csv',index=False)
    pd.DataFrame(inputs.times,index=STAGES,columns=CLASSES).rename_axis('stage').to_csv(processed/'active_minutes.csv')
    comparison, flows, sweep, thresholds, risk, plans = [],[],[],[],[],[]
    meta={'forecast_method':inputs.forecast_method,'forecast_level':inputs.forecast_level,'runs_per_scenario':runs,'preferred':{}}
    for scenario in ('Low','Base','High'):
        settings=inputs.defaults(scenario)
        summary,weekly,feasible=evaluate_options(inputs,settings)
        meta['preferred'][scenario]=[r['option'] for r in feasible]
        expected,elig=inputs.planning(settings)
        for idx,week in enumerate(inputs.weeks):
            for j,category in enumerate(CLASSES):
                plans.append(dict(scenario=scenario,week_start=week,order_class=category,
                                  demand_qty=expected[idx,j],outsource_eligible_qty=elig[idx,j]))
        comparison.extend([row|{'scenario':scenario} for row in summary])
        for option, rows in weekly.items():
            flows.extend([row|{'scenario':scenario,'option':option} for row in rows])
        sweep.append(sensitivity(inputs,settings))
        thresholds.extend(price_break_even(inputs,settings))
        print(scenario,meta['preferred'][scenario],flush=True)
        risk.append(run_risk(inputs,settings,runs))
        print(scenario,'risk complete',flush=True)
    pd.DataFrame(plans).to_csv(scenario_dir/'operational_demand.csv',index=False)
    pd.DataFrame(comparison).to_csv(processed/'investment_options.csv',index=False)
    pd.DataFrame(flows).to_csv(scenario_dir/'weekly_simulation.csv',index=False)
    cases=pd.concat(sweep,ignore_index=True)
    cases.to_csv(scenario_dir/'sensitivity_cases.csv',index=False)
    pd.DataFrame(decision_switches(cases)).to_csv(scenario_dir/'decision_switches.csv',index=False)
    pd.DataFrame(thresholds,columns=['scenario','compared','unit_price_usd','max_feasible_price']).to_csv(scenario_dir/'price_break_even.csv',index=False)
    draws=pd.concat(risk,ignore_index=True)
    draws.to_csv(scenario_dir/'risk_draws.csv',index=False)
    risk_summary(draws).to_csv(scenario_dir/'risk_summary.csv',index=False)
    (processed/'analysis_metadata.json').write_text(json.dumps(meta,indent=2))


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--runs',type=int,default=500)
    args=cli.parse_args()
    if args.runs<1:
        cli.error('runs must be positive')
    main(args.runs)
