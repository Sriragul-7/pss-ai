import frappe
from frappe.utils import flt, getdate
from erpnext.buying.doctype.purchase_order.purchase_order import make_subcontracting_order
from erpnext.controllers.subcontracting_controller import make_rm_stock_entry
from erpnext.manufacturing.doctype.bom.bom import get_bom_items_as_dict
from erpnext.subcontracting.doctype.subcontracting_bom.subcontracting_bom import (
    get_subcontracting_boms_for_finished_goods,
)

from .transfer import transfer

CENTRAL = "Paavu Warehouse - PS&S"
FINISHED = "Wholesale Warehouse - PS&S"
YARN = "Yarn Warehouse - PS&S"
RUNNING = ("Assigned", "In Production", "Near Completion")
ASSIGNMENT = "Paavu Loom Assignment"
LINKS = ("paavu_transfer", "purchase_order", "subcontracting_order", "cone_issue_entry", "assignment")


def active_profile(weaver, lock=False):
    # Serialize submissions for the same weaver before checking for an occupied loom.
    profile = frappe.get_doc("Weaver Profile", weaver, for_update=lock)
    profile.check_permission("read")
    if profile.status != "Active" or not profile.weaver_warehouse:
        frappe.throw("Choose an active weaver with a warehouse.")
    return profile


def free_looms(profile, lock=False):
    # Loom IDs are local to one profile.
    assignment = frappe.qb.DocType(ASSIGNMENT)
    query = (frappe.qb.from_(assignment).select(assignment.loom_id)
             .where(assignment.weaver == profile.name).where(assignment.status.isin(RUNNING)))
    if lock:
        query = query.for_update()
    busy = query.run(pluck=True)
    return {row.loom_id: row.loom_type for row in profile.loom_details
            if row.status == "Active" and row.loom_id not in busy}


def design(profile, loom_type, item_code):
    # Follow the assignment's PAV- to SAR- mapping and ERPNext's active service BOM.
    item = frappe.get_doc("Item", item_code)
    if not item.name.startswith("PAV-") or item.disabled or item.custom_loom_type != loom_type:
        frappe.throw("Choose an enabled paavu matching the loom type.")
    saree = item.name.replace("PAV-", "SAR-", 1)
    if not frappe.db.exists("Item", {"name": saree, "disabled": 0}):
        frappe.throw(f"Missing or disabled saree item {saree} for {item.name}.")
    bom = get_subcontracting_boms_for_finished_goods([saree]).get(saree)
    if not bom:
        frappe.throw(f"No active Subcontracting BOM for {saree}.")
    capacity = item.custom_paavu_capacity
    if not capacity or capacity <= 0:
        frappe.throw("Set a positive paavu capacity on the Item.")
    return frappe._dict(saree=saree, capacity=capacity, bom=bom)


def last_rate(profile, saree):
    # Use the most recent submitted service order for this supplier and finished design.
    prices = frappe.db.sql("""
        SELECT i.rate FROM `tabPurchase Order` p
        JOIN `tabPurchase Order Item` i ON i.parent = p.name
        WHERE p.docstatus = 1 AND p.is_subcontracted = 1
          AND p.supplier = %s AND p.company = %s AND i.fg_item = %s
        ORDER BY p.transaction_date DESC, p.creation DESC, i.idx DESC LIMIT 1
    """, (profile.supplier, profile.company, saree))
    return prices[0][0] if prices else 0


@frappe.whitelist()
def preview(weaver, loom_id=None, paavu_item=None):
    # Return only the fields needed to filter the form and preview BOM quantities.
    frappe.has_permission("Paavu Issue", "create", throw=True)
    profile = active_profile(weaver)
    looms = free_looms(profile)
    result = dict(looms=looms, central=CENTRAL, warehouse=profile.weaver_warehouse)
    if loom_id and paavu_item:
        if loom_id not in looms:
            frappe.throw("This loom is inactive or already has a running paavu.")
        info = design(profile, looms[loom_id], paavu_item)
        materials = get_bom_items_as_dict(info.bom.finished_good_bom, profile.company, info.capacity)
        cones = sum(row.qty for row in materials.values() if not row.sourced_by_supplier)
        result.update(saree=info.saree, capacity=info.capacity, cones=flt(cones, frappe.get_precision("Stock Entry Detail", "qty")),
                      rate=last_rate(profile, info.saree))
    return result


def validate_issue(doc):
    # Recheck the selected serial, warehouse and loom on the server, including at submit.
    lock = doc.docstatus == 1
    profile = active_profile(doc.weaver, lock)
    looms = free_looms(profile, lock)
    if doc.loom_id not in looms:
        frappe.throw("This loom is inactive or already has a running paavu.")
    info = design(profile, looms[doc.loom_id], doc.paavu_item)
    serial = frappe.get_doc("Serial No", doc.paavu_serial_no, for_update=lock)
    if serial.item_code != doc.paavu_item or serial.status != "Active":
        frappe.throw("Choose an active serial for this paavu item.")
    if serial.warehouse not in (CENTRAL, profile.weaver_warehouse):
        frappe.throw("The serial must be in the central or selected weaver warehouse.")
    if frappe.db.get_value(ASSIGNMENT, {"paavu_serial_no": serial.name}, "name", for_update=lock):
        frappe.throw("This paavu serial is already assigned.")
    doc.expected_sarees = info.capacity
    doc.saree_item = info.saree
    if not doc.wage_rate:
        doc.wage_rate = last_rate(profile, info.saree)
    if doc.wage_rate <= 0:
        frappe.throw("Enter the agreed wage per saree.")
    if getdate(doc.assigned_date) > getdate():
        frappe.throw("Stock cannot be issued for a future date.")
    for field in LINKS:
        doc.set(field, None)
    return profile, info, serial


def purchase(doc, profile, bom):
    # ERPNext fills service, UOM and quantity from the active Subcontracting BOM.
    po = frappe.new_doc("Purchase Order")
    po.update(dict(company=profile.company, supplier=profile.supplier, is_subcontracted=1,
                   supplier_warehouse=profile.weaver_warehouse, set_warehouse=FINISHED,
                   transaction_date=doc.assigned_date, schedule_date=doc.assigned_date))
    po.append("items", dict(item_code=bom.service_item, uom=bom.service_item_uom,
                            qty=doc.expected_sarees * bom.conversion_factor, rate=doc.wage_rate,
                            fg_item=doc.saree_item, fg_item_qty=doc.expected_sarees,
                            warehouse=FINISHED, schedule_date=doc.assigned_date))
    po.insert()
    po.submit()
    return po.name


def subcontract(po):
    # Let the mapper generate service and finished rows, then calculate supplied materials.
    order = make_subcontracting_order(po)
    order.set_reserve_warehouse = YARN
    order.insert()
    order.submit()
    return order.name


def send_cones(order, date):
    # Use the standard transfer mapper for all pending supplied rows.
    entry = frappe.get_doc(make_rm_stock_entry(order))
    entry.from_warehouse = YARN
    entry.to_warehouse = frappe.db.get_value("Subcontracting Order", order, "supplier_warehouse")
    entry.set_posting_time = 1
    entry.posting_date = date
    entry.insert()
    entry.submit()
    return entry.name


def post(doc, profile, info, serial):
    # All inserts run in the voucher's transaction. No explicit commits.
    if serial.warehouse != profile.weaver_warehouse:
        entry = transfer(profile.company, doc.paavu_item, [serial.name], CENTRAL,
                         profile.weaver_warehouse, doc.assigned_date)
        entry.submit()
        doc.paavu_transfer = entry.name
    doc.purchase_order = purchase(doc, profile, info.bom)
    doc.subcontracting_order = subcontract(doc.purchase_order)
    doc.cone_issue_entry = send_cones(doc.subcontracting_order, doc.assigned_date)
    assignment = frappe.get_doc(dict(
        doctype=ASSIGNMENT, weaver=doc.weaver, loom_id=doc.loom_id,
        paavu_item=doc.paavu_item, paavu_serial_no=serial.name, assigned_date=doc.assigned_date,
        material_transfer=doc.paavu_transfer, subcontracting_order=doc.subcontracting_order,
    ))
    assignment.insert()
    doc.assignment = assignment.name


def check_cancel(doc):
    # Never act on client-supplied links or remove a productive assignment.
    original = doc.get_doc_before_save()
    for field in LINKS:
        if doc.get(field) != original.get(field):
            frappe.throw("Posted links cannot be changed.")
    assignment = frappe.get_doc(ASSIGNMENT, original.assignment, for_update=True)
    receipt = frappe.db.get_value("Subcontracting Receipt Item",
                                  {"custom_paavu_assignment": assignment.name}, "parent", for_update=True)
    if not receipt:
        receipt = frappe.db.get_value("Subcontracting Receipt Item",
                                      {"subcontracting_order": original.subcontracting_order},
                                      "parent", for_update=True)
    if assignment.produced_qty or receipt:
        frappe.throw("Cannot cancel: this assignment has production or a linked receipt.")
    if assignment.subcontracting_order != original.subcontracting_order:
        frappe.throw("The linked assignment has changed. Review the order before cancelling.")


def reverse(doc):
    # The assignment is non-submittable. Only reverse movements this voucher created.
    name = doc.assignment
    doc.db_set("assignment", None)
    frappe.delete_doc(ASSIGNMENT, name)
    doc.add_comment("Comment", f"Removed unused assignment {name} on cancellation.")
    frappe.get_doc("Stock Entry", doc.cone_issue_entry).cancel()
    frappe.get_doc("Subcontracting Order", doc.subcontracting_order).cancel()
    frappe.get_doc("Purchase Order", doc.purchase_order).cancel()
    if doc.paavu_transfer:
        frappe.get_doc("Stock Entry", doc.paavu_transfer).cancel()
