"""Four short-horizon candidates measured by expanding rolling-origin WAPE."""
import numpy as np
import pandas as pd
from scipy.stats import linregress


def predict(series, method, horizon=4):
    values = np.asarray(series, dtype=float)
    if method == 'Last week':
        return np.full(horizon,values[-1])
    if method == '8-week average':
        return np.full(horizon,values[-8:].mean())
    if method == 'Exponential smoothing':
        level = values[0]
        for value in values[1:]:
            level = .25*value + .75*level
        return np.full(horizon,level)
    if method == 'Damped local trend':
        n = min(20,len(values))
        fit = linregress(np.arange(n),values[-n:])
        steps = np.cumsum(.86 ** np.arange(horizon))
        return np.maximum(0,fit.intercept+fit.slope*(n-1+steps))
    raise ValueError(method)


def evaluate(history):
    demand = history.assign(net=history.released_qty-history.canceled_qty).groupby('week_start').net.sum().sort_index()
    methods = ('Last week','8-week average','Exponential smoothing','Damped local trend')
    scores = []
    predictions = []
    for method in methods:
        errors, actuals = [],[]
        for cutoff in range(24,len(demand)-3):
            actual = demand.iloc[cutoff:cutoff+4].to_numpy()
            forecast = predict(demand.iloc[:cutoff],method)
            errors.extend(forecast-actual)
            actuals.extend(actual)
            for lead, (at, observed, estimate) in enumerate(zip(demand.index[cutoff:cutoff+4],actual,forecast),1):
                predictions.append((method,demand.index[cutoff-1],at,lead,observed,estimate))
        errors = np.asarray(errors)
        scores.append((method,float(np.mean(abs(errors))),float(sum(abs(errors))/sum(actuals)),
                       float(np.sqrt(np.mean(errors**2))),len(errors)))
    result = pd.DataFrame(scores,columns=['method','mae','wape','rmse','predictions']).sort_values(['wape','mae'])
    winner = result.iloc[0].method
    level = float(np.mean(predict(demand,winner)))
    return result,pd.DataFrame(predictions,columns=['method','origin','week_start','lead','actual','forecast']),winner,level
