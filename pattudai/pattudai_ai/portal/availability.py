from math import ceil

import frappe
from frappe.utils import add_days, flt, today

FINISHED_WAREHOUSE = "Wholesale Warehouse - PS&S"
DISPATCH_DAYS = 2
FINISHING_DAYS = 2
NEW_PAAVU_DAYS = 21
MADE_TO_ORDER_LIMIT = 200
RUNNING = ("Assigned", "In Production", "Near Completion")


def production(item_code, booking=False):
    # Serialize requests for the same design until the draft transaction finishes.
    if booking:
        frappe.db.sql("SELECT name FROM tabItem WHERE name = %s FOR UPDATE", (item_code,))

    bins = frappe.get_all("Bin", filters={"item_code": item_code, "warehouse": FINISHED_WAREHOUSE},
                          fields=["actual_qty", "reserved_qty"])
    stock = 0
    for row in bins:
        stock += flt(row.actual_qty) - flt(row.reserved_qty)

    assignments = frappe.get_all(
        "Paavu Loom Assignment",
        filters={"finished_item": item_code, "status": ["in", RUNNING], "docstatus": ["<", 2]},
        fields=["remaining_qty", "average_weekly_production"],
    )
    wip = 0
    weekly = 0
    for row in assignments:
        wip += flt(row.remaining_qty)
        weekly += flt(row.average_weekly_production)

    # A locking read sees drafts committed while this request waited for the item.
    orders = frappe.qb.DocType("Sales Order")
    lines = frappe.qb.DocType("Sales Order Item")
    query = (
        frappe.qb.from_(lines).join(orders).on(lines.parent == orders.name)
        .select(lines.qty, lines.delivered_qty)
        .where(lines.item_code == item_code)
        .where(orders.docstatus.isin([0, 1]))
        .where(orders.status.notin(["Closed", "Cancelled"]))
    )
    if booking:
        query = query.for_update()
    booked = 0
    for qty, delivered in query.run():
        booked += flt(qty) - flt(delivered)
    return stock, wip, weekly, booked


def promise(item_code, qty, snapshot=None, start=None):
    # Open orders consume capacity across shops, including unconfirmed drafts.
    if snapshot is None:
        snapshot = production(item_code)
    stock, wip, weekly, booked = snapshot
    atp = stock + wip - booked
    maximum = min(500, max(0, int(atp + MADE_TO_ORDER_LIMIT)))
    start = start or today()

    # Never promise stock beyond the remaining unbooked capacity.
    if qty > atp:
        status = "Made to order"
        days = NEW_PAAVU_DAYS
        en = "A new weaving run is needed."
        ta = "புதிய பாவு தேவை."
    elif qty <= stock:
        status = "Available now"
        days = DISPATCH_DAYS
        en = "In stock. Allow two days for dispatch."
        ta = "கையிருப்பில் உள்ளது. அனுப்ப இரண்டு நாட்கள் தேவை."
    else:
        status = "In production"
        # When output has not been recorded, retain the conservative 21-day estimate.
        days = NEW_PAAVU_DAYS
        en = "Weekly output is not yet recorded. Estimated date."
        ta = "வார உற்பத்தி இன்னும் பதிவாகவில்லை. தோராயமான தேதி."
        if weekly > 0:
            extra = qty - stock
            days = ceil(extra / weekly * 7) + FINISHING_DAYS
            en = "Includes two days for finishing."
            ta = "இறுதிப் பணிக்கு இரண்டு நாட்கள் சேர்க்கப்பட்டுள்ளன."

    return dict(atp=atp, maximum=maximum, status=status, promise_date=add_days(start, days),
                reason_en=en, reason_ta=ta)


def preview_ranges(item_code):
    # Compress equal dates for offline previews. Booking always checks fresh figures.
    snapshot = production(item_code)
    start = today()
    ranges = []
    for qty in range(1, 501):
        result = promise(item_code, qty, snapshot, start)
        if ranges and ranges[-1]["estimate"] == result:
            ranges[-1]["through"] = qty
        else:
            ranges.append({"through": qty, "estimate": result})
    return ranges
