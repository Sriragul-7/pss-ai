from collections import defaultdict
from datetime import timedelta
from statistics import mean, stdev

from . import config as cfg


def festival_factor(start):
    # A forecast week overlapping a festival gets the window's multiplier once.
    for offset in range(cfg.DAYS_PER_WEEK):
        day = start + timedelta(days=offset)
        for first, last, factor in cfg.FESTIVALS:
            if first <= (day.month, day.day) <= last:
                return factor
    return 1.0


def type_means(history):
    # Give each loom one vote, irrespective of the number of observed weeks.
    groups = defaultdict(list)
    for rows in history.values():
        if rows:
            groups[rows[-1].loom_type].append(mean(row.sarees for row in rows))
    return {kind: mean(values) for kind, values in groups.items()}


def holt(values):
    # Forecast one step before updating the level and damped slope.
    if not values:
        return 0, 0, 0
    level = values[0]
    trend = 0
    errors = []
    for actual in values[1:]:
        damped = cfg.DAMPING * trend
        prediction = level + damped
        errors.append(actual - prediction)
        previous = level
        level = cfg.ALPHA * actual + (1 - cfg.ALPHA) * prediction
        trend = cfg.BETA * (level - previous) + (1 - cfg.BETA) * damped
    sigma = stdev(errors) if len(errors) >= 2 else 0
    return level, trend, sigma


def forecast(values, peer_mean, start, weeks):
    # Shrink sparse estimates toward the type mean, then adjust for festivals.
    level, trend, sigma = holt(values)
    n = len(values)
    weight = 1.0
    if n < cfg.SPARSE_WEEKS and peer_mean is not None:
        weight = n / (n + cfg.PRIOR_WEEKS)
    result = []
    for week in range(weeks):
        trend *= cfg.DAMPING
        level += trend
        expected = weight * max(0, level) + (1 - weight) * (peer_mean or 0)
        factor = festival_factor(start + timedelta(weeks=week))
        # Even perfectly steady output has uncertainty in the coming week.
        weekly_mean = expected * factor
        weekly_sigma = max(sigma * factor, cfg.SIGMA_FLOOR_RATIO * weekly_mean)
        result.append((weekly_mean, weekly_sigma))
    return result
