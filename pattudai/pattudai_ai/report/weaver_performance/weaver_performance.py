import frappe
from frappe import _
from frappe.utils import add_days, flt, getdate

TARGET = 120
RUNNING = ("Assigned", "In Production", "Near Completion")


def execute(filters=None):
    filters = frappe._dict(filters or {})
    filters.company = filters.company or frappe.defaults.get_user_default("Company")
    if not filters.company:
        frappe.throw(_("Select a company."))
    if not frappe.has_permission("Company", "read", filters.company):
        frappe.throw(_("Company access denied."), frappe.PermissionError)
    filters.to_date = getdate(filters.to_date)
    filters.from_date = getdate(filters.from_date or add_days(filters.to_date, -55))
    if filters.from_date > filters.to_date:
        frappe.throw(_("From Date must be on or before To Date."))

    rows, weekly = get_data(filters)
    return get_columns(), rows, None, get_chart(filters, rows, weekly), get_summary(rows)


def get_columns():
    # Keep the profile link first so each row identifies its weaver.
    fields = [
        ("weaver", _("Weaver"), "Link", "Weaver Profile"),
        ("supplier", _("Supplier"), "Link", "Supplier"),
        ("active_looms", _("Active Looms"), "Int", None),
        ("running", _("Running Paavus"), "Int", None),
        ("utilization", _("Loom Utilization %"), "Percent", None),
        ("received", _("Sarees Received"), "Float", None),
        ("rejected", _("Rejected Sarees"), "Float", None),
        ("rejection", _("Rejection %"), "Percent", None),
        ("weekly_output", _("Avg Weekly Output per Loom"), "Float", None),
        ("completed", _("Paavus Completed"), "Int", None),
        ("yield_qty", _("Average Yield per Completed Paavu"), "Float", None),
        ("shortfall", _("Shortfall vs Target"), "Float", None),
        ("on_target", _("On Target %"), "Percent", None),
        ("due", _("Next Paavu Due"), "Date", None),
    ]
    columns = []
    for key, label, kind, options in fields:
        columns.append(dict(fieldname=key, label=label, fieldtype=kind,
                            options=options, width=max(135, len(label) * 8 + 24)))
    return columns


def divide(value, denominator):
    if not denominator:
        return 0
    return value / denominator


def get_profiles(filters):
    # Apply user permissions before adding production data.
    conditions = {"company": filters.company}
    if filters.weaver:
        conditions["name"] = filters.weaver
    profiles = frappe.get_list("Weaver Profile", filters=conditions,
                               fields=["name", "supplier"], order_by="name", limit_page_length=0)
    rows = {}
    for profile in profiles:
        rows[profile.name] = frappe._dict(
            weaver=profile.name, supplier=profile.supplier, running=0, received=0,
            rejected=0, completed=0, produced=0, shortfall=0, hits=0, due=None,
            active=set(), occupied=set()
        )

    looms = frappe.db.sql("""
        SELECT l.parent, l.loom_id, l.status
        FROM `tabWeaver Loom` l
        JOIN `tabWeaver Profile` w ON w.name = l.parent
        WHERE w.company = %(company)s AND l.parentfield = 'loom_details'
          AND l.parenttype = 'Weaver Profile'
          AND (%(loom_type)s IS NULL OR l.loom_type = %(loom_type)s)
    """, filters, as_dict=True)
    for loom in looms:
        row = rows.get(loom.parent)
        if row and loom.status == "Active":
            row.active.add(loom.loom_id)
    if filters.loom_type:
        matching = {loom.parent for loom in looms}
        rows = {key: row for key, row in rows.items() if key in matching}
    return rows


def add_assignments(filters, rows):
    # Use the last submitted receipt when automatic completion left closure_date empty.
    assignments = frappe.db.sql("""
        SELECT a.weaver, a.loom_id, a.status, a.replacement_required_by,
               a.produced_qty, a.paavu_item, COALESCE(a.closure_date, last.posted) AS ended
        FROM `tabPaavu Loom Assignment` a
        LEFT JOIN (
            SELECT i.custom_paavu_assignment AS assignment, MAX(r.posting_date) AS posted
            FROM `tabSubcontracting Receipt` r
            JOIN `tabSubcontracting Receipt Item` i ON i.parent = r.name
            WHERE r.company = %(company)s AND r.docstatus = 1 AND r.is_return = 0
            GROUP BY i.custom_paavu_assignment
        ) last ON last.assignment = a.name
        WHERE a.company = %(company)s AND a.docstatus < 2
          AND (%(weaver)s IS NULL OR a.weaver = %(weaver)s)
          AND (%(loom_type)s IS NULL OR a.loom_type = %(loom_type)s)
    """, filters, as_dict=True)
    has_target = frappe.get_meta("Item").has_field("custom_target_sarees")
    targets = {}
    for assignment in assignments:
        row = rows.get(assignment.weaver)
        if not row:
            continue
        if assignment.status in RUNNING:
            row.running += 1
            if assignment.loom_id in row.active:
                row.occupied.add(assignment.loom_id)
            due = assignment.replacement_required_by
            if due and (not row.due or due < row.due):
                row.due = due
            continue
        if assignment.status not in ("Completed", "Closed") or not assignment.ended:
            continue
        if not filters.from_date <= getdate(assignment.ended) <= filters.to_date:
            continue
        item = assignment.paavu_item
        if has_target and item and item not in targets:
            targets[item] = flt(frappe.db.get_value("Item", item, "custom_target_sarees"))
        target = targets.get(item) or TARGET
        produced = flt(assignment.produced_qty)
        row.completed += 1
        row.produced += produced
        row.shortfall += max(0, target - produced)
        if produced >= target:
            row.hits += 1


def get_data(filters):
    # Count each assignment once, independently of its number of receipt items.
    filters.weaver = filters.weaver or None
    filters.loom_type = filters.loom_type or None
    days = (filters.to_date - filters.from_date).days + 1
    weekly = [0] * ((days + 6) // 7)
    rows = get_profiles(filters)
    add_assignments(filters, rows)
    receipts = frappe.db.sql("""
        SELECT a.weaver, r.posting_date, SUM(i.qty) AS accepted, SUM(i.rejected_qty) AS rejected
        FROM `tabSubcontracting Receipt` r
        JOIN `tabSubcontracting Receipt Item` i ON i.parent = r.name
        JOIN `tabPaavu Loom Assignment` a ON a.name = i.custom_paavu_assignment
        WHERE r.docstatus = 1 AND r.is_return = 0 AND a.docstatus < 2
          AND r.company = %(company)s AND a.company = r.company
          AND r.posting_date BETWEEN %(from_date)s AND %(to_date)s
          AND (%(weaver)s IS NULL OR a.weaver = %(weaver)s)
          AND (%(loom_type)s IS NULL OR a.loom_type = %(loom_type)s)
        GROUP BY a.weaver, r.posting_date
    """, filters, as_dict=True)
    for receipt in receipts:
        row = rows.get(receipt.weaver)
        if row:
            row.received += flt(receipt.accepted)
            row.rejected += flt(receipt.rejected)
            week = (receipt.posting_date - filters.from_date).days // 7
            weekly[week] += flt(receipt.accepted)

    for row in rows.values():
        row.active_looms = len(row.pop("active"))
        row.used = len(row.pop("occupied"))
        row.utilization = divide(100 * row.used, row.active_looms)
        row.rejection = divide(100 * row.rejected, row.received + row.rejected)
        row.weekly_output = divide(row.received, days / 7 * row.active_looms)
        row.yield_qty = divide(row.pop("produced"), row.completed)
        row.on_target = divide(100 * row.pop("hits"), row.completed)
    return list(rows.values()), weekly


def get_chart(filters, rows, weekly):
    # Include empty weeks so gaps in production remain visible.
    if filters.weaver:
        labels = []
        for week in range(len(weekly)):
            labels.append(str(add_days(filters.from_date, week * 7)))
        datasets = [dict(name=_("Received"), values=weekly)]
        return dict(type="line", data=dict(labels=labels, datasets=datasets))

    labels = [row.weaver for row in rows]
    datasets = [
        dict(name=_("Received"), values=[row.received for row in rows]),
        dict(name=_("Rejected"), values=[row.rejected for row in rows]),
    ]
    return dict(type="bar", data=dict(labels=labels, datasets=datasets))


def get_summary(rows):
    # Weight rates by actual quantities and looms across all weavers.
    accepted = sum(row.received for row in rows)
    rejected = sum(row.rejected for row in rows)
    active = sum(row.active_looms for row in rows)
    used = sum(row.pop("used") for row in rows)
    below = 0
    for row in rows:
        if row.shortfall > 0:
            below += 1
    return [
        dict(label=_("Total Sarees Received"), value=accepted, datatype="Float"),
        dict(label=_("Overall Rejection %"), value=divide(100 * rejected, accepted + rejected), datatype="Percent"),
        dict(label=_("Overall Loom Utilization %"), value=divide(100 * used, active), datatype="Percent"),
        dict(label=_("Weavers Below Target"), value=below, datatype="Int"),
    ]
