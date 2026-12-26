"""Validate and adapt tabular contracts to numerical model inputs."""
from dataclasses import dataclass
from pathlib import Path
import numpy as np
import pandas as pd
from .capacity_model import STAGES, CLASSES, LIMITS, active_times
from .forecasting import evaluate

ROOT=Path(__file__).resolve().parents[1]
RAW=ROOT/'data/raw'
FILES=('historical_orders_weekly','labor_by_stage_week','stage_samples','facility_limits','weekly_plan','option_inputs','targets')
NAMES={'A':'Current operations','B':'Additional shift','C':'Limited outsourcing','D':'Warehouse expansion'}


@dataclass(frozen=True)
class Option:
    code: str
    added_hours: np.ndarray
    added_limits: np.ndarray
    effective: int
    overtime_cost: float
    regular_cost: float
    cost_rows: tuple


@dataclass(frozen=True)
class Settings:
    scenario: str = 'Base'
    demand_multiplier: float = 1.
    bulky_share: float | None = None
    overtime_multiplier: float = 1.
    productivity: float = 1.
    outsource_price: float = 5.25
    outsource_cap: int = 480
    expansion_delay: int = 10
    implementation_shift: int = 0
    expansion_capex_multiplier: float = 1.

    def effective_week(self,option):
        if option.code=='A':
            return 1
        start=self.expansion_delay if option.code=='D' else option.effective
        return max(1,start+self.implementation_shift)


@dataclass
class Inputs:
    tables: dict
    weeks: np.ndarray
    forecasts: dict
    classes: dict
    eligibility: dict
    backlog: np.ndarray
    paid_hours: np.ndarray
    productivity: np.ndarray
    limits: np.ndarray
    times: np.ndarray
    common_payroll: float
    variable_rate: float
    options: dict
    targets: dict
    forecast_method: str
    forecast_level: float
    forecast_scores: pd.DataFrame
    forecast_errors: pd.DataFrame

    def defaults(self,scenario='Base'):
        provider=self.tables['option_inputs'].query("option_id=='C' and stage=='Standard'").iloc[0]
        return Settings(scenario=scenario,outsource_price=float(provider.outsourcing_fee_per_order_usd),
                        outsource_cap=int(provider.outsourcing_cap_qty), expansion_delay=self.options['D'].effective)

    def planning(self,settings,shocks=None):
        nominal=self.forecasts[settings.scenario] 
        total = nominal.sum(axis=1)*settings.demand_multiplier
        if shocks is not None:
            total=total*shocks.demand
        total=np.rint(total).astype(int)
        bulky_share=self.classes[settings.scenario] if settings.bulky_share is None else settings.bulky_share
        bulky=np.rint(total*bulky_share).astype(int)
        standard=total-bulky
        eligible=np.minimum(standard,np.rint(standard*self.eligibility[settings.scenario]).astype(int))
        return np.column_stack([standard,bulky]),np.column_stack([eligible,np.zeros_like(eligible)])


def get_tables(directory=RAW):
    return {name:pd.read_csv(directory/f'{name}.csv') for name in FILES}


def array_by(table,category,labels,columns):
    index=pd.MultiIndex.from_product([sorted(table.week_start.unique()),list(labels)],names=['week_start',category])
    out=table.set_index(['week_start',category]).loc[index,list(columns)].to_numpy(dtype=float)
    return out.reshape(-1,len(labels),len(columns))


def load_inputs(directory=RAW):
    tables=get_tables(directory)
    scores,errors,method,level=evaluate(tables['historical_orders_weekly'])
    lbr=array_by(tables['labor_by_stage_week'],'stage',STAGES,
                 ['regular_hours','overtime_hours','productive_hours','base_hourly_cost_usd','overtime_rate_usd'])
    productivity=lbr[:,:,2]/(lbr[:,:,0]+lbr[:,:,1])
    recurring_overtime=np.minimum(lbr[:,:,1],np.array([9,20,8]))
    paid=lbr[:,:,0]+recurring_overtime
    phys=array_by(tables['facility_limits'],'stage',STAGES,LIMITS)
    forecast,class_share,eligibility={},{},{}
    plan=tables['weekly_plan']
    # Raw plans intentionally share a peak profile. Forecast fixes the level, not the seasonal pattern.
    base=plan.loc[plan.scenario_id.eq('Base')].groupby('week_start').demand_qty.sum().iloc[:4].mean()
    for name,group in plan.groupby('scenario_id'):
        values=array_by(group,'order_class',CLASSES,['demand_qty','outsource_eligible_qty'])
        base_demand=values[:,:,0]
        forecast[name]=np.rint(base_demand*level/base)
        class_share[name]=base_demand[:,1]/base_demand.sum(axis=1)
        eligibility[name]=values[:,0,1]/base_demand[:,0]
    first_week=plan.week_start.min()
    backlog=plan.loc[plan.scenario_id.eq('Base') & plan.week_start.eq(first_week)].set_index('order_class').loc[list(CLASSES),'starting_backlog_qty'].to_numpy(dtype=int)
    options={}
    for code, group in tables['option_inputs'].groupby('option_id'):
        hours=np.zeros(3)
        limits=np.zeros((3,3))
        ot,reg=0.,0.
        rows=tuple(group.drop_duplicates('cost_id').to_dict('records'))
        for idx,stage in enumerate(STAGES):
            subset=group[group.stage.eq(stage)]
            for entry in subset.itertuples():
                hours[idx]+=entry.added_hours
                if entry.added_limit_orders:
                    limits[idx,np.any(np.isfinite(phys[:,idx,:]),axis=0)] += entry.added_limit_orders
                if entry.cost_type=='overtime':
                    ot+=entry.added_hours*lbr[0,idx,4]
                elif entry.cost_type=='regular':
                    reg+=entry.added_hours*lbr[0,idx,3]
        options[code]=Option(code,hours,limits,int(group.effective_week.iloc[0]),ot,reg,rows)
    return Inputs(tables=tables,weeks=np.array(sorted(plan.week_start.unique())),forecasts=forecast,
                  classes=class_share,eligibility=eligibility,backlog=backlog,paid_hours=paid,
                  productivity=productivity,limits=phys,times=active_times(tables['stage_samples']),
                  common_payroll=float(np.sum(lbr[:,:,0]*lbr[:,:,3]+recurring_overtime*lbr[:,:,4])),
                  variable_rate=float(tables['option_inputs'].query("option_id=='A'").internal_variable_usd.sum()),
                  options=options,targets=tables['targets'].set_index('scenario_id').to_dict('index'),
                  forecast_method=method,forecast_level=level,forecast_scores=scores,forecast_errors=errors)
