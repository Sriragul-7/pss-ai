from collections import defaultdict
from datetime import timedelta
from statistics import mean, median, stdev

from . import config as cfg


def cusum(rows, window_start):
    # Use the first four defined weekly ratios as a fixed baseline, not a moving target.
    ratios = []
    for row in rows:
        if row.standard_qty > 0:
            ratios.append((row.week_start, row.issued_qty / row.standard_qty))
    if len(ratios) <= cfg.BASELINE_WEEKS:
        return None
    baseline = [value for _, value in ratios[:cfg.BASELINE_WEEKS]]
    center = mean(baseline)
    sigma = max(stdev(baseline), cfg.SIGMA_FLOOR)
    score = 0.0
    for week, value in ratios[cfg.BASELINE_WEEKS:]:
        score = max(0, score + value - center - cfg.CUSUM_K * sigma)
        if week >= window_start and score >= cfg.CUSUM_H * sigma:
            return week
    return None


def position(history, start):
    # Sum quantities first. A week with no standard has no meaningful issue ratio.
    rows = [row for row in history if row.week_start >= start]
    if not rows:
        return None
    last = rows[-1]
    issued = sum(row.issued_qty for row in rows)
    standard = sum(row.standard_qty for row in rows)
    weekly = standard / cfg.WINDOW_WEEKS
    shortage = -sum(min(0, row.adjustment_qty) for row in rows)
    excess = max(0, issued - standard * (1 + cfg.WASTE_ALLOWANCE) - cfg.BUFFER_WEEKS * weekly)
    alarm = cusum(history, start)
    sources = {row.source for row in rows}
    source = last.source if len(sources) == 1 else "Mixed"
    return dict(
        weaver=last.weaver, supplier=last.supplier, raw_material=last.raw_material, source=source,
        issued=issued, standard=standard, balance=last.balance_qty,
        issue_ratio=issued / standard if standard else 0,
        cover_weeks=last.balance_qty / weekly if weekly else 0,
        shrinkage_pct=100 * shortage / issued if issued else 0,
        value_at_risk=round(excess * last.valuation_rate, 2),
        cusum_alarm=int(alarm is not None), alarm_week=alarm,
    )


def peer_stats(rows):
    # Compare like materials only. Exclude undefined ratios from both medians.
    groups = defaultdict(list)
    for row in rows:
        if row["standard"] > 0:
            groups[row["raw_material"]].append(row["issue_ratio"])
    stats = {}
    for material, ratios in groups.items():
        center = median(ratios)
        mad = median(abs(ratio - center) for ratio in ratios)
        stats[material] = (center, max(mad, cfg.MAD_FLOOR))
    return stats


def classify(row, stats):
    # Higher-severity signals take priority. Keep every contributing reason on one line.
    investigate = []
    watch = []
    alarm_week = row.pop("alarm_week")
    z = 0.0
    if row["standard"] > 0:
        center, spread = stats[row["raw_material"]]
        ratio = row["issue_ratio"]
        z = cfg.ROBUST_SCALE * (ratio - center) / spread
        comparison = f"Issue ratio {ratio:.2f} vs peer median {center:.2f} (z {z:.2f})"
        if z >= cfg.INVESTIGATE_Z:
            investigate.append(comparison)
        elif z >= cfg.WATCH_Z:
            watch.append(comparison)
    if alarm_week:
        investigate.append(f"CUSUM alarm week of {alarm_week}")
    if row["shrinkage_pct"] > 100 * cfg.SHRINKAGE_LIMIT:
        investigate.append(f"Negative counts equal {row['shrinkage_pct']:.2f}% of issues")
    if row["cover_weeks"] > cfg.BUFFER_WEEKS + cfg.EXTRA_COVER_WEEKS:
        watch.append(f"Balance covers {row['cover_weeks']:.2f} weeks")
    row["peer_z"] = z
    row["flag"] = "Normal"
    if investigate:
        row["flag"] = "Investigate"
    elif watch:
        row["flag"] = "Watch"
    reasons = investigate + watch
    if not row["standard"]:
        reasons.append("No standard consumption recorded. Ratio and cover unavailable.")
    row["reason"] = " · ".join(reasons)


def analyse(histories, end):
    # The end Monday is exclusive so the run always compares complete calendar weeks.
    start = end - timedelta(weeks=cfg.WINDOW_WEEKS)
    rows = []
    for key in sorted(histories):
        row = position(histories[key], start)
        if row:
            rows.append(row)
    stats = peer_stats(rows)
    for row in rows:
        classify(row, stats)
    return rows
