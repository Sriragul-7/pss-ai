from collections import Counter
from datetime import timedelta

import frappe
from frappe.utils import cint, getdate

from . import config as cfg
from .history import load_history, running_assignments, sync_from_receipts
from .monte_carlo import exhaustion_date, exhaustion_dates, simulate
from .output_model import forecast, type_means
from .scheduler import schedule


def existing_cover(assignments):
    # Read only central serials and linked, non-cancelled Work Orders.
    stock = frappe.get_all(
        "Serial No", filters={"warehouse": cfg.CENTRAL, "status": "Active"},
        pluck="item_code",
    )
    names = [a.work_order for a in assignments if a.work_order]
    orders = {}
    if names:
        for order in frappe.get_all("Work Order", filters={"name": ["in", names], "docstatus": ["<", 2]},
                                    fields=["name", "planned_end_date"]):
            orders[order.name] = getdate(order.planned_end_date) if order.planned_end_date else None
    return Counter(stock), orders


def analyse(assignment, rows, peer_mean, today, horizon):
    # Extend beyond the planning horizon to avoid censoring slow looms at week four.
    values = [row.sarees for row in rows]
    weekly = forecast(values, peer_mean, today, cfg.MAX_WEEKS)
    samples = simulate(assignment.name, today, assignment.remaining_qty, weekly)
    p10, p50, p90 = exhaustion_dates(today, samples)
    need_by = exhaustion_date(today, samples, cfg.RISK_QUANTILE)
    demo = sum(row.source == "Demo" for row in rows)
    notes = [f"{len(rows) - demo} Receipts weeks, {demo} Demo weeks."]
    if len(rows) < cfg.SPARSE_WEEKS and peer_mean is not None:
        notes.append(f"Blended with {assignment.loom_type} mean {peer_mean:.2f}.")
    if not p90:
        notes.append(f"Missing dates exceed {cfg.MAX_WEEKS} weeks or lack output history.")
    if need_by and need_by >= today + timedelta(weeks=horizon):
        notes.append("P20 need-by date outside this planning horizon.")
    notes.append("Weekly mean ± sigma: " + ", ".join(f"{mu:.1f} ± {sd:.1f}" for mu, sd in weekly[:horizon]))
    row = dict(
        assignment=assignment.name, weaver=assignment.weaver, loom_id=assignment.loom_id,
        remaining_qty=assignment.remaining_qty, weekly_mean=weekly[0][0], weekly_sigma=weekly[0][1],
        history_weeks=len(rows), exhaust_p10=p10, exhaust_p50=p50, exhaust_p90=p90,
        existing_forecast_date=assignment.expected_exhaustion_date, need_by_date=need_by,
        cover="None", note=" ".join(notes),
    )
    return dict(row=row, samples=samples, work_order=assignment.work_order,
                item=assignment.next_planned_paavu or assignment.paavu_item, demo=demo)


@frappe.whitelist(methods=["POST"])
def run_planner(horizon_weeks=cfg.HORIZON_WEEKS):
    # Only managers and the internal Administrator scheduler can generate plans.
    if frappe.session.user != "Administrator":
        frappe.only_for(list(cfg.ROLES))
    horizon = cint(horizon_weeks)
    if not 1 <= horizon <= cfg.MAX_WEEKS:
        frappe.throw(f"Choose between 1 and {cfg.MAX_WEEKS} weeks.")
    today = getdate()
    current = sync_from_receipts()
    history = load_history(today, current)
    peers = type_means(history)
    assignments = running_assignments()
    plans = []
    for assignment in assignments:
        key = (assignment.weaver, assignment.loom_id)
        plans.append(analyse(assignment, history[key], peers.get(assignment.loom_type), today, horizon))

    stock, orders = existing_cover(assignments)
    tasks = schedule(plans, stock, orders, today)
    cutoff = today + timedelta(weeks=horizon)
    due = sum(bool(task["recommended_make_date"] and task["recommended_make_date"] < cutoff)
              for task in tasks)
    high = sum(plan["row"]["risk_level"] == "High" for plan in plans)
    demo = sum(plan["demo"] for plan in plans)
    summary = (f"{len(plans)} running assignments. {high} high risk. {due} starts in {horizon} weeks. "
               f"{demo} synthetic Demo loom-weeks used. Recommendations only.")
    run = frappe.get_doc(dict(
        doctype="Paavu Plan Run", run_date=today, horizon_weeks=horizon,
        simulations=cfg.SIMULATIONS, make_days=cfg.MAKE_DAYS, paavu_per_day=cfg.PAAVU_PER_DAY,
        summary=summary, looms=[plan["row"] for plan in plans], tasks=tasks,
    ))
    run.insert(ignore_permissions=True)
    return run.name
