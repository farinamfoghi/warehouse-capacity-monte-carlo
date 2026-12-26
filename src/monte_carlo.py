"""Paired Monte Carlo: every alternative receives each shared demand/operating draw."""
from dataclasses import dataclass
import numpy as np
import pandas as pd
from .optimization import evaluate_options
from .generate_data import SEED


@dataclass(frozen=True)
class Shocks:
    demand: np.ndarray
    productivity: np.ndarray
    processing: np.ndarray
    equipment: np.ndarray
    labor: np.ndarray
    provider: np.ndarray


def generate_shocks(rng,n,sigma):
    weekly = np.empty(n)
    weekly[0]=rng.normal(0,sigma)
    for k in range(1,n):
        weekly[k]=.55*weekly[k-1]+rng.normal(0,sigma*np.sqrt(1-.55**2))
    year=rng.normal(0,.035)
    demand=np.clip(1+year+weekly,.72,1.36)
    staffing=rng.normal(0,.022,n)
    labor=np.clip(1+staffing-.16*np.maximum(weekly,0),.87,1.06)
    productivity=np.clip(1+.5*staffing+rng.normal(0,.014,n)-.12*np.maximum(weekly,0),.87,1.06)
    processing=np.clip(1+rng.normal(0,.028)+rng.normal(0,.018,n)+.18*np.maximum(weekly,0),.9,1.14)
    equipment=np.where(rng.random(n)<np.clip(.045+.22*np.maximum(weekly,0),0,.15),rng.uniform(.74,.91,n),1.)
    provider=np.where(rng.random(n)<.085,rng.uniform(.55,.86,n),1.)
    return Shocks(demand,productivity,processing,equipment,labor,provider)


def run_risk(inputs,settings,runs=500,seed=SEED):
    rng=np.random.default_rng(seed)
    chosen=inputs.forecast_errors[inputs.forecast_errors.method.eq(inputs.forecast_method)]
    errors=(chosen.actual-chosen.forecast)/chosen.actual
    uncertainty=max(.025,min(.085,float(errors.std())*.78))
    records=[]
    for run in range(runs):
        shared=generate_shocks(rng,len(inputs.weeks),uncertainty)
        summary,_,feasible=evaluate_options(inputs,settings,shocks=shared,detailed=False)
        winner=feasible[0]['option'] if feasible else 'None'
        for row in summary:
            records.append({k:row[k] for k in ('option','name','annual_service','peak_backlog','incremental_cost','feasible')}
                | {'scenario':settings.scenario,'run':run+1,'winner':winner,
                   'demand_total':row['demand'],'meets_service':row['annual_service']+1e-9>=inputs.targets[settings.scenario]['min_due_week_fill_pct']})
    return pd.DataFrame(records)


def risk_summary(draws):
    return draws.groupby(['scenario','option','name'],sort=True).agg(
        runs=('run','count'),service_p10=('annual_service',lambda x:x.quantile(.1)),
        median_service=('annual_service','median'),service_p90=('annual_service',lambda x:x.quantile(.9)),
        meets_service=('meets_service','mean'),feasible_share=('feasible','mean'),backlog_median=('peak_backlog','median'),
        backlog_p90=('peak_backlog',lambda x:x.quantile(.9)),backlog_p95=('peak_backlog',lambda x:x.quantile(.95)),
        median_cost=('incremental_cost','median'),cost_p90=('incremental_cost',lambda x:x.quantile(.9))).reset_index()
