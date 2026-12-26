"""Generate weekly synthetic inputs with a fixed seed. Run as a module."""
from pathlib import Path
import numpy as np
import pandas as pd
from .capacity_model import STAGES, CLASSES, LIMITS
from .warehouse_simulation import Batch, finish_week

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT/'data/raw'
SEED = 20251228
HIST = pd.date_range('2024-12-30',periods=52,freq='W-MON')
PLAN = pd.date_range('2025-12-29',periods=52,freq='W-MON')
TIMES = np.array([[3.0,6.1],[3.6,6.8],[2.6,4.6]])


def seasonal(week):
    return 1 + .19*np.exp(-((week-46)/4.5)**2) - .085*np.exp(-((week-51)/1.5)**2)


def generate(target=RAW):
    rng = np.random.default_rng(SEED)
    target.mkdir(parents=True,exist_ok=True)
    orders, labor, facilities, samples = [],[],[],[]
    queue = []
    backlog = np.zeros(2,dtype=int)
    for index, week in enumerate(HIST):
        gross = round((2045+index*9.2)*seasonal(index) + rng.normal(0,92))
        mix = np.clip(.235+.055*np.sin(index/7)+.001*index+rng.normal(0,.025),.15,.40)
        released = np.array([gross-round(gross*mix),round(gross*mix)])
        cancelled = rng.binomial(released,.009)
        net = released-cancelled
        regular = np.round(np.array([234,211,209])+rng.normal(0,[6,6,5]),1)
        overtime = np.round(np.clip((int(backlog.sum())+gross-2170)/26,0,20)*np.array([.45,1.,.40]),1)
        if index>=48:
            overtime[1] += 22
        product = np.clip(np.array([.846,.851,.852])+rng.normal(0,.018,3),.77,.91)
        productive = (regular+overtime)*product
        limits = np.array([[3580.,np.nan,np.nan],[3000.,3220.,np.nan],[np.nan,np.nan,3090.]])
        if index in (14,35,45):
            limits[1,0] = 2220
        if index in (18,47):
            limits[2,2] = 2380
        # Historical realized rates vary around the time study's active processing rates.
        actual_times = TIMES*rng.lognormal(0,.027,(3,1))
        queue.append(Batch(net.copy(),np.zeros(2,dtype=int),index))
        internal,external,due,_ = finish_week(queue,productive*60,limits,actual_times,0,index)
        queue = [batch for batch in queue if batch.quantities.any()]
        later = sum((batch.quantities for batch in queue),start=np.zeros(2,dtype=int))
        for i,category in enumerate(CLASSES):
            orders.append([week,category,released[i],cancelled[i],internal[i],external[i],backlog[i],later[i],due[i]])
        for i,stage in enumerate(STAGES):
            labor.append([week,stage,[240,216,216][i],regular[i],overtime[i],round(productive[i],3),[22,24,25][i],[33,36,37.5][i]])
            facilities.append([week,stage,*limits[i]])
        backlog = later
    for si,stage in enumerate(STAGES):
        for ci,category in enumerate(CLASSES):
            for k in range(75):
                valid = int(k not in (17,63))
                value = TIMES[si,ci] * rng.lognormal(0,.145) if valid else (-1.0 if k==17 else TIMES[si,ci]*4)
                samples.append([f'T-{len(samples)+1:04}',category,stage,HIST[int(rng.integers(0,52))],round(value,3),valid])
    plan = []
    # A planning contract: volumes are net due in-week; scenario factors are management inputs.
    for name, scale, bulky_share in [('Low',.91,.25),('Base',1.00,.29),('High',1.12,.34)]:
        for i, week in enumerate(PLAN):
            total = round((2450+3.7*i)*seasonal(i)*scale)
            bulky = round(total*bulky_share)
            for j, count in enumerate([total-bulky,bulky]):
                plan.append([name,week,CLASSES[j],count,int(backlog[j]) if i==0 else None,round(count*.86) if j==0 else 0])
    options = [
        ['A','Operations',1,0,0,0,0,.82,0,0,'A-variable','common'],
        ['B','Packing',3,62,0,0,0,0,0,0,'B-packing','overtime'],
        ['B','Loading',3,9,0,0,0,0,0,0,'B-loading','overtime'],
        ['B','Admin',3,0,0,9500,265,0,0,0,'B-setup','setup'],
        ['C','Standard',5,0,0,0,0,0,5.25,535,'C-unit','vendor'],
        ['C','Admin',5,0,0,14500,230,0,0,0,'C-setup','setup'],
        ['D','Picking',10,13,280,0,0,0,0,0,'D-picking','regular'],
        ['D','Packing',10,99,920,0,0,0,0,0,'D-packing','regular'],
        ['D','Loading',10,34,590,0,0,0,0,0,'D-loading','regular'],
        ['D','Facility',10,0,0,182000,415,0,0,0,'D-capex','capex'],
        ['D','Admin',10,0,0,12000,0,0,0,0,'D-training','setup'],
    ]
    targets = [[scenario,.95,limit,'2025-12-29',budget] for scenario,limit,budget
               in [('Low',1200,410000),('Base',1700,430000),('High',2450,490000)]]
    outputs = {
        'historical_orders_weekly':(orders,'week_start order_class released_qty canceled_qty completed_internal_qty completed_external_qty starting_backlog_qty ending_backlog_qty due_week_completed_qty'),
        'labor_by_stage_week':(labor,'week_start stage scheduled_hours regular_hours overtime_hours productive_hours base_hourly_cost_usd overtime_rate_usd'),
        'stage_samples':(samples,'sample_id order_class stage sample_date minutes_per_order valid_flag'),
        'facility_limits':(facilities,['week_start','stage',*LIMITS]),
        'weekly_plan':(plan,'scenario_id week_start order_class demand_qty starting_backlog_qty outsource_eligible_qty'),
        'option_inputs':(options,'option_id stage effective_week added_hours added_limit_orders one_time_cost_usd weekly_fixed_usd internal_variable_usd outsourcing_fee_per_order_usd outsourcing_cap_qty cost_id cost_type'),
        'targets':(targets,'scenario_id min_due_week_fill_pct max_ending_backlog_qty decision_week max_first_year_cash_usd'),
    }
    for name,(rows,columns) in outputs.items():
        pd.DataFrame(rows,columns=columns.split() if isinstance(columns,str) else columns).to_csv(target/f'{name}.csv',index=False)
    return {key:len(value[0]) for key,value in outputs.items()}


if __name__=='__main__':
    print(generate())
