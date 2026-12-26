"""Audit one-factor decisions and bound feasible cost crossovers."""
from dataclasses import replace
import numpy as np
import pandas as pd
from scipy.optimize import brentq
from .optimization import evaluate_options


def sensitivity(inputs,settings):
    bulky=float(np.mean(inputs.classes[settings.scenario])) if settings.bulky_share is None else settings.bulky_share
    grid={
        'demand_multiplier':np.linspace(.80,1.22,22)*settings.demand_multiplier,
        'bulky_share':np.unique(np.clip(np.array([-.10,-.05,0,.05,.10])+bulky,0,1)),
        'overtime_multiplier':settings.overtime_multiplier*np.array([.70,.85,1.,1.2,1.5]),
        'productivity':settings.productivity*np.array([.90,.95,1.,1.05,1.1]),
        'outsource_price':settings.outsource_price*np.array([.55,.75,1.,1.25,1.55]),
        'outsource_cap':sorted(set(max(0,round(v*settings.outsource_cap)) for v in (.5,.75,1,1.3,1.6))),
        'expansion_capex_multiplier':np.array([.65,.85,1.,1.2,1.5]),
        'expansion_delay':sorted({1,2,3,4,6,8,10,14,18,settings.expansion_delay}),
        'implementation_shift':[-2,0,2,5,9],
    }
    rows=[]
    for field, values in grid.items():
        for value in values:
            value=int(value) if field in ('outsource_cap','expansion_delay','implementation_shift') else float(value)
            states,_,feasible=evaluate_options(inputs,replace(settings,**{field:value}),detailed=False)
            decision=feasible[0]['option'] if feasible else 'None'
            for r in states:
                rows.append(dict(scenario=settings.scenario,parameter=field,value=value,decision=decision,
                                 **{k:r[k] for k in ('option','annual_service','peak_backlog','incremental_cost','feasible','violations')}))
    return pd.DataFrame(rows)


def price_break_even(inputs,settings):
    """Price-only differences are affine. Require feasibility throughout each tested bracket."""
    values=(0., max(15.,2*settings.outsource_price))
    anchor,_,_=evaluate_options(inputs,settings,detailed=False)
    c=next(r for r in anchor if r['option']=='C')
    if not c['external'] or any(k in c['violations'] for k in ('service','Backlog')):
        return []
    # The C budget limits the eligible upper price; all other C constraints are price invariant.
    budget=inputs.targets[settings.scenario]['max_first_year_cash_usd']
    upper=min(values[1],(budget-c['incremental_cost']+settings.outsource_price*c['external'])/c['external'])
    if upper<=values[0]:
        return []
    results=[]
    for alt in anchor:
        if not alt['feasible'] or alt['option']=='C':
            continue
        def cash_gap(price):
            return c['incremental_cost']+(price-settings.outsource_price)*c['external']-alt['incremental_cost']
        if cash_gap(0.)*cash_gap(upper)<=0:
            equal=brentq(cash_gap,0.,upper)
            results.append(dict(scenario=settings.scenario,compared=f"C vs {alt['option']}",unit_price_usd=equal,max_feasible_price=upper))
    return results


def decision_switches(sweep):
    ordered=sweep[sweep.option.eq('A')][['scenario','parameter','value','decision']]
    findings=[]
    for (scenario,parameter),group in ordered.groupby(['scenario','parameter']):
        rows=list(group.sort_values('value').itertuples())
        findings.extend(dict(scenario=scenario,parameter=parameter,lower=prior.value,upper=cur.value,
                             from_option=prior.decision,to_option=cur.decision)
                        for prior,cur in zip(rows,rows[1:]) if prior.decision!=cur.decision)
    return findings
