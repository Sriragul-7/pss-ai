from collections import defaultdict
from datetime import timedelta

import frappe
from frappe.utils import getdate

from . import config as cfg


def monday(day):
    # Group all dates in the same calendar week under its Monday.
    return day - timedelta(days=day.weekday())


def running_assignments():
    # These are snapshots only. No Assignment document is ever saved.
    return frappe.get_all(
        "Paavu Loom Assignment",
        filters={"status": ["in", cfg.RUNNING], "docstatus": ["<", 2]},
        fields=["name", "weaver", "loom_id", "loom_type", "remaining_qty", "paavu_item",
                "next_planned_paavu", "work_order", "expected_exhaustion_date"],
        order_by="name",
    )


def save_week(loom, week, source, sarees):
    # Repeated syncs replace the total for this source, never add to the old total.
    key = dict(weaver=loom.weaver, loom_id=loom.loom_id, week_start=week, source=source)
    old = frappe.db.get_value("Weaver Weekly Output", key, ["name", "sarees", "assignment", "loom_type"],
                              as_dict=True)
    values = dict(sarees=sarees, assignment=loom.name, loom_type=loom.loom_type)
    if not old:
        doc = frappe.new_doc("Weaver Weekly Output")
        doc.update(key)
        doc.update(values)
        doc.insert(ignore_permissions=True)
    elif old.sarees != sarees or old.assignment != loom.name or old.loom_type != loom.loom_type:
        frappe.db.set_value("Weaver Weekly Output", old.name, values)


def sync_from_receipts():
    # Only accepted pieces from submitted, non-return receipt lines count.
    rows = frappe.db.sql("""
        SELECT a.name, a.weaver, a.loom_id, a.loom_type, r.posting_date, i.qty
        FROM `tabSubcontracting Receipt` r
        JOIN `tabSubcontracting Receipt Item` i ON i.parent = r.name
        JOIN `tabPaavu Loom Assignment` a ON a.name = i.custom_paavu_assignment
        WHERE r.docstatus = 1 AND r.is_return = 0
        ORDER BY r.posting_date, r.name, i.idx
    """, as_dict=True)
    totals = defaultdict(int)
    latest = {}
    for row in rows:
        key = (row.weaver, row.loom_id, monday(row.posting_date))
        totals[key] += int(row.qty)
        latest[key] = row
    for key, total in totals.items():
        save_week(latest[key], key[2], "Receipts", total)
    return set(totals)


def load_history(run_date, current_receipts):
    # Use the last 12 complete weeks. A partially collected week would depress output.
    end = monday(run_date)
    start = end - timedelta(weeks=cfg.HISTORY_WEEKS)
    rows = frappe.get_all(
        "Weaver Weekly Output",
        filters={"week_start": ["between", [start, end - timedelta(days=1)]]},
        fields=["weaver", "loom_id", "loom_type", "week_start", "sarees", "source"],
        order_by="week_start, source",
    )
    chosen = {}
    for row in rows:
        key = (row.weaver, row.loom_id, getdate(row.week_start))
        # Preserve historical rows after cancellation, but exclude obsolete receipt totals.
        if row.source == "Receipts" and key not in current_receipts:
            continue
        if key not in chosen or row.source == "Receipts":
            chosen[key] = row
    history = defaultdict(list)
    for row in chosen.values():
        history[(row.weaver, row.loom_id)].append(row)
    return history
