from collections import defaultdict
from datetime import timedelta

import frappe
from frappe.utils import getdate

from .config import WEEKLY


def monday(day):
    # Match each posting date to its calendar week.
    return day - timedelta(days=day.weekday())


def profiles():
    # Only stock held in the weaver's own warehouse belongs to this position.
    return frappe.get_all("Weaver Profile", filters={"weaver_warehouse": ["is", "set"]},
                          fields=["name", "supplier", "weaver_warehouse"], order_by="name")


def movements():
    # Use stock UOM and the running balance from the ledger. Exclude paavus and finished sarees.
    return frappe.db.sql("""
        SELECT w.name AS weaver, s.item_code AS material, s.posting_date,
               s.qty_after_transaction, s.valuation_rate, s.actual_qty, e.purpose
        FROM `tabStock Ledger Entry` s
        JOIN `tabWeaver Profile` w ON w.weaver_warehouse = s.warehouse
        JOIN tabItem i ON i.name = s.item_code
        LEFT JOIN `tabStock Entry` e ON s.voucher_type = 'Stock Entry'
            AND s.voucher_no = e.name AND e.docstatus = 1
        WHERE s.is_cancelled = 0 AND s.docstatus = 1 AND s.posting_date <= %s
          AND i.item_group NOT IN ('Paavu', 'Sarees')
        ORDER BY s.posting_datetime, s.creation, s.name
    """, (getdate(),), as_dict=True)


def consumption():
    # Count the actual standard booked once per supplied item, never order requirements.
    return frappe.db.sql("""
        SELECT w.name AS weaver, i.rm_item_code AS material, r.posting_date, i.consumed_qty
        FROM `tabSubcontracting Receipt` r
        JOIN `tabSubcontracting Receipt Supplied Item` i ON i.parent = r.name
        JOIN `tabWeaver Profile` w ON w.weaver_warehouse = r.supplier_warehouse
            AND w.supplier = r.supplier
        WHERE r.docstatus = 1 AND r.is_return = 0 AND r.posting_date <= %s
    """, (getdate(),), as_dict=True)


def adjustments():
    # Keep the signed net count difference, separate from issued stock.
    return frappe.db.sql("""
        SELECT w.name AS weaver, i.item_code AS material, r.posting_date, i.quantity_difference
        FROM `tabStock Reconciliation` r
        JOIN `tabStock Reconciliation Item` i ON i.parent = r.name
        JOIN `tabWeaver Profile` w ON w.weaver_warehouse = i.warehouse
        JOIN tabItem m ON m.name = i.item_code
        WHERE r.docstatus = 1 AND r.posting_date <= %s
          AND m.item_group NOT IN ('Paavu', 'Sarees')
    """, (getdate(),), as_dict=True)


def empty_week():
    # An absent closing balance means carry the previous close forward.
    return dict(issued_qty=0.0, standard_qty=0.0, adjustment_qty=0.0)


def collect_positions():
    # Aggregate the three independent sources without joining and duplicating their rows.
    pairs = defaultdict(lambda: defaultdict(empty_week))
    for move in movements():
        week = pairs[move.weaver, move.material][monday(move.posting_date)]
        if move.purpose in ("Send to Subcontractor", "Material Transfer") and move.actual_qty > 0:
            week["issued_qty"] += move.actual_qty
        week["balance_qty"] = move.qty_after_transaction
        week["valuation_rate"] = move.valuation_rate
    for row in consumption():
        week = pairs[row.weaver, row.material][monday(row.posting_date)]
        week["standard_qty"] += row.consumed_qty or 0
    for row in adjustments():
        week = pairs[row.weaver, row.material][monday(row.posting_date)]
        week["adjustment_qty"] += row.quantity_difference or 0
    return pairs


def save_week(profile, material, start, source, values):
    # Update only this detector's source-specific position, with no cumulative re-addition.
    key = dict(weaver=profile.name, raw_material=material, week_start=start, source=source)
    values = dict(values, supplier=profile.supplier, warehouse=profile.weaver_warehouse)
    previous = frappe.db.get_value(WEEKLY, key, ["name", *values], as_dict=True)
    if not previous:
        frappe.get_doc(dict(doctype=WEEKLY, **key, **values)).insert(ignore_permissions=True)
    elif any(previous[field] != value for field, value in values.items()):
        frappe.db.set_value(WEEKLY, previous.name, values)


def sync_from_ledger():
    # Retain quiet weeks so a positive balance stays visible even after issues stop.
    people = {profile.name: profile for profile in profiles()}
    current = set()
    for (weaver, material), weeks in collect_positions().items():
        start = min(weeks)
        balance = rate = 0
        while start <= monday(getdate()):
            values = weeks[start]
            balance = values.setdefault("balance_qty", balance)
            rate = values.setdefault("valuation_rate", rate)
            save_week(people[weaver], material, start, "Ledger", values)
            current.add((weaver, material, start))
            start += timedelta(weeks=1)
    return current


def histories(current, end):
    # A real week always wins. Ignore old ledger keys after source cancellation.
    records = frappe.get_all(WEEKLY, filters={"week_start": ["<", end]},
        fields=["weaver", "supplier", "raw_material", "week_start", "source", "issued_qty",
                "standard_qty", "balance_qty", "adjustment_qty", "valuation_rate"],
        order_by="week_start, source")
    chosen = {}
    for row in records:
        key = (row.weaver, row.raw_material, row.week_start)
        if row.source == "Ledger" and key not in current:
            continue
        if key not in chosen or row.source == "Ledger":
            chosen[key] = row
    result = defaultdict(list)
    for row in chosen.values():
        result[row.weaver, row.raw_material].append(row)
    return result
