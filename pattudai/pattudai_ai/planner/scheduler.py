from collections import Counter
from datetime import timedelta

from . import config as cfg
from .monte_carlo import quantile_days


def idle_metrics(samples, lead_days):
    # Count only exhaustion strictly before readiness. Include zero-idle futures in both means.
    early = 0
    total_idle = 0.0
    for days in samples:
        if days < lead_days:
            early += 1
            total_idle += lead_days - days
    return early / len(samples), total_idle / len(samples)


def decision(probability, expected_idle, cover):
    # Coverage takes precedence. Otherwise the same probability drives both decisions.
    if cover == "Work Order":
        return "Covered", "Already covered by Work Order"
    if cover == "Stock Paavu":
        return "Covered", "Use stock"
    if probability > cfg.HIGH_RISK:
        return "High", "Cannot meet date"
    if probability >= cfg.RISK_QUANTILE:
        risk, action = "Medium", "Make urgently"
    else:
        risk, action = "Low", "Make"
    # A long expected delay overrides the action even at a lower probability.
    if expected_idle >= cfg.IDLE_DAY_LIMIT:
        action = "Cannot meet date"
    return risk, action


def assess(plan, task, today):
    # Calculate once after allocation, using the actual planned ready date.
    row = plan["row"]
    if not task["ready_date"]:
        if row["cover"] == "Work Order":
            row["risk_level"] = "Covered"
            task["action"] = "Already covered by Work Order"
            task["reason"] = f'{plan["work_order"]}: no planned end date. Idle risk unavailable.'
        else:
            task["reason"] = "No P20 date within the simulation. Review output history."
        return

    lead = (task["ready_date"] - today).days
    probability, expected = idle_metrics(plan["samples"], lead)
    row["p_idle"] = task["p_idle"] = probability * 100
    task["expected_idle_days"] = expected
    row["risk_level"], task["action"] = decision(probability, expected, row["cover"])
    reason = f"p_idle {probability:.1%}, expected idle {expected:.2f} days"
    if row["cover"] == "Work Order":
        reason += f' ({plan["work_order"]})'
    elif row["cover"] == "Stock Paavu":
        reason += " (central stock)"
    task["reason"] = reason


def reserve_day(today, latest, used, capacity):
    # Try the latest on-time slot first. If today is full, take the first free day.
    day = latest
    while day >= today and used[day] >= capacity:
        day -= timedelta(days=1)
    if day < today:
        day = today
        while used[day] >= capacity:
            day += timedelta(days=1)
    used[day] += 1
    return day


def urgency(plan):
    # Rank by fractional P20 exhaustion so the earliest loom gets first choice.
    days = quantile_days(plan["samples"], cfg.RISK_QUANTILE)
    return days, plan["row"]["assignment"]


def schedule(plans, stock, orders, today, capacity=cfg.PAAVU_PER_DAY):
    # Each serial and each production slot can be allocated only once in this plan.
    if capacity < 1:
        raise ValueError("Daily capacity must be positive.")
    used = Counter()
    available = Counter(stock)
    tasks = []
    for plan in sorted(plans, key=urgency):
        row = plan["row"]
        item = plan["item"]
        task = dict(assignment=row["assignment"], paavu_item=item,
                    recommended_make_date=None, ready_date=None)
        if plan["work_order"] in orders:
            row["cover"] = "Work Order"
            task["ready_date"] = orders[plan["work_order"]]
        elif available[item] > 0:
            available[item] -= 1
            row["cover"] = "Stock Paavu"
            task["ready_date"] = today
        elif row["need_by_date"]:
            latest = row["need_by_date"] - timedelta(days=cfg.MAKE_DAYS)
            day = reserve_day(today, latest, used, capacity)
            task["recommended_make_date"] = day
            task["ready_date"] = day + timedelta(days=cfg.MAKE_DAYS)
        assess(plan, task, today)
        tasks.append(task)
    return tasks
