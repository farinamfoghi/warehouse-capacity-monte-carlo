"""Weekly FIFO with per-class time consumption and explicit 3PL eligibility."""
from dataclasses import dataclass
import numpy as np
from .capacity_model import max_fill, stage_capacity


@dataclass
class Batch:
    quantities: np.ndarray
    eligible: np.ndarray
    age: int


def remaining_orders(starting, demand, internal, external):
    left = starting + demand - internal - external
    if left < 0:
        raise ValueError('Completions exceed available orders.')
    return left


def finish_week(queue, productive, physical, times, external_cap, current_week):
    external = np.zeros(2, dtype=int)
    internal = np.zeros(2, dtype=int)
    due = np.zeros(2, dtype=int)
    used = np.zeros(3)
    for batch in queue:
        if external_cap <= 0:
            break
        take = min(int(batch.eligible[0]), external_cap)
        batch.quantities[0] -= take
        batch.eligible[0] -= take
        external[0] += take
        external_cap -= take
        if batch.age == current_week:
            due[0] += take
    ceiling = np.where(np.isnan(physical), np.inf, physical).min()
    for batch in queue:
        if not batch.quantities.any():
            continue
        take = max_fill(batch.quantities, productive-used, ceiling-internal.sum(), times)
        if batch.quantities[0] > 0:
            # Keep the eligible fraction of the remaining standard cohort.
            removed = int(np.floor(batch.eligible[0] * take[0] / batch.quantities[0] + .5))
            batch.eligible[0] -= removed
        batch.quantities -= take
        internal += take
        used += times @ take
        if batch.age == current_week:
            due += take
        if batch.quantities.any():
            break
    return internal, external, due, used


def simulate(inputs, option, settings, shocks=None, detailed=True):
    from .cost_model import charges
    weeks = len(inputs.weeks)
    # Column order is shared by historical and planning CSVs.
    demand,eligible = inputs.planning(settings,shocks)
    queue = [Batch(inputs.backlog.copy(), np.zeros(2,dtype=int), -1)]
    # The initial overdue stock is not covered by the new provider's eligibility certificate.
    rows = []
    old = inputs.backlog.copy()
    for week in range(weeks):
        active = week+1 >= settings.effective_week(option)
        added = option.added_hours if active else np.zeros(3)
        limits = inputs.limits[week].copy()
        if active:
            limits = limits + option.added_limits
        productivity = np.clip(inputs.productivity[week]*settings.productivity,0.,1.)
        times = inputs.times
        availability = 1.
        external_availability = 1.
        if shocks is not None:
            productivity = np.clip(productivity*shocks.productivity[week],.62,.94)
            limits *= shocks.equipment[week]
            times = times * shocks.processing[week]
            availability = shocks.labor[week]
            external_availability = shocks.provider[week]
        productive = 60 * (inputs.paid_hours[week] + added) * productivity * availability
        available = old + demand[week]
        mix = available[1]/available.sum() if available.sum() else 0
        external_cap = int(np.floor(settings.outsource_cap*external_availability)) if active and option.code=='C' else 0
        queue.append(Batch(demand[week].copy(),eligible[week].copy(),week))
        internal, external, due, used = finish_week(queue,productive,limits,times,external_cap,week)
        queue = [batch for batch in queue if batch.quantities.any()]
        new = sum((batch.quantities for batch in queue),start=np.zeros(2,dtype=int))
        assert int(new.sum()) == remaining_orders(int(old.sum()),int(demand[week].sum()),int(internal.sum()),int(external.sum()))
        due_qty = int(due.sum())
        added_pay, provider_fee, fixed, setup, capex = charges(option, settings, week, active, int(external.sum()))
        row = dict(week_start=inputs.weeks[week],week=week+1,starting=int(old.sum()),demand=int(demand[week].sum()),
                   internal=int(internal.sum()),external=int(external.sum()),due=due_qty,ending=int(new.sum()),
                   service=due_qty/demand[week].sum() if demand[week].sum() else 1.,paid_addition=added_pay,
                   provider_fee=provider_fee,fixed=fixed,setup=setup,capex=capex,standard_external=int(external[0]),
                   bulky_external=int(external[1]))
        if detailed:
            cap,labor = stage_capacity(productive,limits,times,mix)
            row.update(bulky_share=mix, bottleneck=int(np.argmin(cap)),capacity=int(min(cap)))
            for idx, stage in enumerate(('picking','packing','loading')):
                row.update({stage+'_capacity':int(cap[idx]),stage+'_labor_capacity':int(labor[idx]),
                            stage+'_added_hours':float(added[idx]),stage+'_minutes':float(used[idx]),
                            stage+'_minutes_available':float(productive[idx]),stage+'_utilization':float(used[idx]/productive[idx]),
                            stage+'_physical_utilization':float(internal.sum()/np.nanmin(limits[idx])) if np.isfinite(limits[idx]).any() and np.nanmin(limits[idx])>0 else 0.})
        rows.append(row)
        old = new
    return rows
