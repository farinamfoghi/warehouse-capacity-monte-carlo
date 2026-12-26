"""Validate raw grains, calendars, quantities, contract timing and reconciliation."""
import json
import numpy as np
import pandas as pd
from .generate_data import HIST, PLAN
from .capacity_model import CLASSES, STAGES, LIMITS
from .inputs import ROOT, RAW, get_tables


def validate(directory=RAW):
    tables=get_tables(directory)
    history=tables['historical_orders_weekly']
    labor=tables['labor_by_stage_week']
    samples=tables['stage_samples']
    facilities=tables['facility_limits']
    plan=tables['weekly_plan']
    options=tables['option_inputs']
    targets=tables['targets']
    keys={'historical_orders_weekly':['week_start','order_class'],'labor_by_stage_week':['week_start','stage'],
          'stage_samples':['sample_id'],'facility_limits':['week_start','stage'],'weekly_plan':['scenario_id','week_start','order_class'],
          'option_inputs':['cost_id'],'targets':['scenario_id']}
    for name, fields in keys.items():
        assert not tables[name][fields].isna().any().any()
        assert not tables[name].duplicated(fields).any()
    for frames,calendar,category,values in (([history],HIST,'order_class',CLASSES),
            ([labor,facilities],HIST,'stage',STAGES),
            ([group for _,group in plan.groupby('scenario_id')],PLAN,'order_class',CLASSES)):
        domain=pd.MultiIndex.from_product([calendar.strftime('%Y-%m-%d'),values],names=['week_start',category])
        for table in frames:
            actual=table.set_index(['week_start',category]).index
            assert len(actual)==len(domain) and len(domain.difference(actual))==0
    assert set(plan.scenario_id)==set(targets.scenario_id)=={'Low','Base','High'}
    net=history.released_qty-history.canceled_qty
    done=history.completed_internal_qty+history.completed_external_qty
    assert (history.select_dtypes('number')>=0).all().all()
    assert (done<=net+history.starting_backlog_qty).all()
    assert (history.ending_backlog_qty==history.starting_backlog_qty+net-done).all()
    assert (history.due_week_completed_qty==(done-history.starting_backlog_qty).clip(lower=0)).all()
    for _, group in history.sort_values('week_start').groupby('order_class'):
        assert np.array_equal(group.ending_backlog_qty.iloc[:-1],group.starting_backlog_qty.iloc[1:])
    actual=labor.regular_hours+labor.overtime_hours
    assert (labor.select_dtypes('number')>=0).all().all()
    assert (labor.productive_hours<=actual+1e-8).all() and (actual>0).all()
    assert (facilities[list(LIMITS)].fillna(0)>=0).all().all()
    assert set(samples.valid_flag)=={0,1}
    valid=samples.loc[samples.valid_flag.eq(1)]
    assert (valid.minutes_per_order>0).all() and valid.groupby(['stage','order_class']).size().min()>30
    sample_dates=pd.to_datetime(samples.sample_date)
    assert sample_dates.between(pd.Timestamp(HIST[0]),pd.Timestamp(HIST[-1])+pd.Timedelta(days=6)).all()
    assert (plan[['demand_qty','outsource_eligible_qty']]>=0).all().all()
    assert (plan.outsource_eligible_qty<=plan.demand_qty).all()
    assert plan.loc[plan.order_class.eq('Bulky'),'outsource_eligible_qty'].eq(0).all()
    earliest=plan.week_start.min()
    initial=history[history.week_start.eq(history.week_start.max())].set_index('order_class').ending_backlog_qty
    for _,group in plan[plan.week_start.eq(earliest)].groupby('scenario_id'):
        assert (group.set_index('order_class').starting_backlog_qty==initial).all()
    assert plan.loc[plan.week_start.ne(earliest),'starting_backlog_qty'].isna().all()
    assert set(options.option_id)==set('ABCD') and options.groupby('option_id').effective_week.nunique().eq(1).all()
    assert (options.select_dtypes('number')>=0).all().all() and options.effective_week.between(1,52).all()
    assert options.loc[options.added_hours.gt(0),'stage'].isin(STAGES).all()
    assert options.loc[options.outsourcing_cap_qty.gt(0),'stage'].eq('Standard').all()
    assert targets.min_due_week_fill_pct.between(0,1).all()
    assert (targets[['max_ending_backlog_qty','max_first_year_cash_usd']]>0).all().all()
    assert targets.decision_week.eq(earliest).all()
    return {'status':'passed','source_rows':{k:len(v) for k,v in tables.items()},'seed_opening_backlog':int(initial.sum()),
            'excluded_time_samples':int(samples.valid_flag.eq(0).sum()),'historical_flow_rows_reconciled':len(history)}


if __name__=='__main__':
    evidence=validate()
    (ROOT/'data/processed').mkdir(exist_ok=True,parents=True)
    (ROOT/'data/processed/data_validation.json').write_text(json.dumps(evidence,indent=2))
    print(json.dumps(evidence,indent=2))
