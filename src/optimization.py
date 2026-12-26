"""Exact enumeration over the four contractually distinct operating choices."""
import numpy as np
from .cost_model import annual_cost
from .inputs import NAMES
from .warehouse_simulation import simulate


def summarize(rows,baseline,inputs,settings,option):
    target=inputs.targets[settings.scenario]
    demand=sum(r['demand'] for r in rows)
    service=sum(r['due'] for r in rows)/demand if demand else 1.
    peak=max(r['ending'] for r in rows)
    completed=sum(r['internal']+r['external'] for r in rows)
    cash=annual_cost(rows,baseline,inputs)
    violations=[]
    if service+1e-9<target['min_due_week_fill_pct']:
        violations.append('Annual service below target')
    if peak>target['max_ending_backlog_qty']:
        violations.append('Backlog exceeds limit')
    if cash['incremental_cost']>target['max_first_year_cash_usd']+1e-9:
        violations.append('Cash exceeds budget')
    return dict(option=option.code,name=NAMES[option.code],effective_week=settings.effective_week(option),
                demand=demand,completed=completed,annual_service=service,peak_backlog=peak,ending_backlog=rows[-1]['ending'],
                below_target_weeks=sum(r['service']<target['min_due_week_fill_pct'] for r in rows),
                mean_internal_capacity=float(np.mean([r['capacity'] for r in rows])) if 'capacity' in rows[0] else float('nan'),
                external=sum(r['external'] for r in rows),cash_per_fulfilled=cash['total_cash']/completed if completed else None,
                feasible=not violations,violations='; '.join(violations),**cash)


def evaluate_options(inputs,settings,shocks=None,detailed=True):
    weekly={code:simulate(inputs,opt,settings,shocks,detailed=detailed) for code,opt in inputs.options.items()}
    summary=[summarize(rows,weekly['A'],inputs,settings,inputs.options[code]) for code,rows in weekly.items()]
    feasible=sorted((r for r in summary if r['feasible']),key=lambda row:(row['incremental_cost'],row['option']))
    return summary,weekly,feasible
