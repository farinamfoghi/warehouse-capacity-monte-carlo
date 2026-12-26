"""First-year operating cash relative to the same-world current operations."""
def charges(option, settings, week, active, external):
    if not active:
        return 0.,0.,0.,0.,0.
    labor=option.overtime_cost*settings.overtime_multiplier+option.regular_cost
    vendor=settings.outsource_price*external
    fixed=sum(row['weekly_fixed_usd'] for row in option.cost_rows)
    setup,capex=0.,0.
    if week+1==settings.effective_week(option):
        for row in option.cost_rows:
            if row['cost_type']=='capex':
                capex+=row['one_time_cost_usd']*settings.expansion_capex_multiplier
            else:
                setup+=row['one_time_cost_usd']
    return labor,vendor,fixed,setup,capex


def annual_cost(rows, baseline, inputs):
    internal=sum(row['internal'] for row in rows)
    baseline_internal=sum(row['internal'] for row in baseline)
    common=inputs.common_payroll+baseline_internal*inputs.variable_rate
    labor=float(sum(row['paid_addition'] for row in rows))
    vendor=float(sum(row['provider_fee'] for row in rows))
    fixed=float(sum(row['fixed'] for row in rows))
    setup=float(sum(row['setup'] for row in rows))
    capex=float(sum(row['capex'] for row in rows))
    # Variable handling is paid per internal order. Changes in completions can increase or reduce it.
    variable=float((internal-baseline_internal)*inputs.variable_rate)
    incremental=labor+vendor+fixed+setup+capex+variable
    return dict(common_cash=common,added_labor=labor,provider_fees=vendor,added_fixed=fixed,setup=setup,
                capex=capex,net_variable_cash=variable,incremental_cost=incremental,total_cash=common+incremental)
