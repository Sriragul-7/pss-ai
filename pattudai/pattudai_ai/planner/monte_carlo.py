from datetime import timedelta
from math import ceil
from random import Random

from . import config as cfg


def exhaust_days(remaining, forecast, rng):
    # Reject negative draws and interpolate within the last week.
    if remaining <= 0:
        return 0.0
    for week, (mean, sigma) in enumerate(forecast):
        output = mean
        if sigma > 0:
            output = rng.gauss(mean, sigma)
            while output < 0:
                output = rng.gauss(mean, sigma)
        if output >= remaining:
            fraction = remaining / output
            return (week + fraction) * cfg.DAYS_PER_WEEK
        remaining -= output
    # No credible date within the simulation bound; do not invent an exhaustion.
    return float("inf")


def simulate(name, run_date, remaining, forecast):
    # A private generator makes results independent of assignment ordering.
    rng = Random(f"{name}:{run_date.isoformat()}")
    samples = []
    for _ in range(cfg.SIMULATIONS):
        samples.append(exhaust_days(remaining, forecast, rng))
    return sorted(samples)


def quantile_days(samples, probability):
    # Use the same nearest-rank convention for the deadline and report columns.
    return samples[ceil(probability * len(samples)) - 1]


def exhaustion_date(run_date, samples, probability):
    # The calendar date starts at midnight, before any fractional part of the day.
    days = quantile_days(samples, probability)
    if days == float("inf"):
        return None
    return run_date + timedelta(days=int(days))


def exhaustion_dates(run_date, samples):
    # The three reporting percentiles describe the spread of the simulation.
    return [exhaustion_date(run_date, samples, q) for q in cfg.QUANTILES]
