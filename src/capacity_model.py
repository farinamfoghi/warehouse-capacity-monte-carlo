"""Stage resources, order-mix capacity and whole-order FIFO allocations."""
import numpy as np

STAGES = ('Picking', 'Packing', 'Loading')
CLASSES = ('Standard', 'Bulky')
LIMITS = ('equipment_limit_orders', 'space_limit_orders', 'dock_limit_orders')


def active_times(samples):
    valid = samples.loc[samples['valid_flag'].eq(1) & samples['minutes_per_order'].gt(0)]
    grouped = valid.groupby(['stage', 'order_class'])['minutes_per_order'].median().unstack()
    return grouped.loc[list(STAGES), list(CLASSES)].to_numpy()


def labor_capacity(hours, productive_share, active_minutes):
    return int(np.floor(60 * hours * productive_share / active_minutes))


def stage_capacity(productive_minutes, limits, times, share):
    means = times @ np.array([1-share, share])
    physical = np.where(np.isnan(limits), np.inf, limits)
    labor = np.floor(productive_minutes / means)
    return np.minimum(labor, physical.min(axis=1)).astype(int), labor.astype(int)


def proportional_fill(qty, count):
    total = int(sum(qty))
    if count >= total:
        return qty.copy()
    # A half-order remainder is assigned to Standard, deterministically.
    bulky = (2 * int(qty[1]) * count + total - 1) // (2 * total)
    return np.array([count - bulky, bulky], dtype=int)


def max_fill(qty, productive, physical_remaining, times):
    def fits(taken):
        return np.all(times @ taken <= productive + 1e-8)

    upper = int(min(qty.sum(), physical_remaining))
    if upper > 0 and fits(proportional_fill(qty, upper)):
        return proportional_fill(qty, upper)
    low = 0
    while low < upper:
        mid = (low + upper + 1) // 2
        if fits(proportional_fill(qty, mid)):
            low = mid
        else:
            upper = mid - 1
    return proportional_fill(qty, low) if low else np.zeros(2, dtype=int)
