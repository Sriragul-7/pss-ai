from html import escape

import frappe
from erpnext.stock.doctype.serial_no.serial_no import get_serial_nos
from erpnext.stock.serial_batch_bundle import get_serial_nos_from_bundle

from .transfer import transfer

MANAGERS = ["Pattudai Stock Manager", "Pattudai Production Manager"]


def finished_serials(entry, item):
    # Read the finished row, never a raw material or the inward bundle as a transfer bundle.
    serials = []
    quantity = 0
    for row in entry.items:
        if row.item_code == item and row.is_finished_item:
            quantity += row.transfer_qty
            if row.serial_and_batch_bundle:
                serials.extend(get_serial_nos_from_bundle(row.serial_and_batch_bundle))
            else:
                serials.extend(get_serial_nos(row.serial_no))
    if not serials or len(set(serials)) != quantity or len(serials) != quantity:
        raise ValueError("Finished paavu serial numbers are incomplete. Check the Manufacture entry.")
    return serials


def managers():
    # A user holding both roles receives just one task and one in-app alert.
    members = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", MANAGERS]},
                             pluck="parent")
    if not members:
        return []
    return frappe.get_all("User", filters={"name": ["in", members], "enabled": 1},
                          pluck="name", order_by="name")


def message_users(delivery, message):
    # Every ToDo references the delivery. Its first ToDo is also linked on the log.
    users = managers()
    if not users:
        frappe.log_error(title="Paavu Delivery: no enabled managers", message=delivery.name)
    for user in users:
        todo = frappe.get_doc(dict(
            doctype="ToDo", allocated_to=user, assigned_by=frappe.session.user,
            reference_type=delivery.doctype, reference_name=delivery.name,
            description=escape(message), status="Open",
        )).insert(ignore_permissions=True)
        if not delivery.todo:
            delivery.db_set("todo", todo.name)
        frappe.get_doc(dict(
            doctype="Notification Log", type="Alert", for_user=user,
            from_user=frappe.session.user, subject=escape(message),
            document_type=delivery.doctype, document_name=delivery.name,
        )).insert(ignore_permissions=True)


def create_delivery(entry, work):
    # Claim the unique Work Order before attempting any draft movement.
    if frappe.db.exists("Paavu Delivery", {"work_order": work.name}):
        return
    delivery = frappe.get_doc(dict(doctype="Paavu Delivery", work_order=work.name,
                                   paavu_item=work.production_item, status="Needs attention"))
    delivery.insert(ignore_permissions=True)
    frappe.db.savepoint("paavu_draft")
    try:
        # v16 can write the inward bundle ID directly to the saved child row during submit.
        posted = frappe.get_doc("Stock Entry", entry.name)
        serials = finished_serials(posted, work.production_item)
        delivery.serial_nos = "\n".join(serials)
        if not work.custom_paavu_assignment:
            raise ValueError("No Paavu Loom Assignment linked to the replacement Work Order.")
        assignment = frappe.get_doc("Paavu Loom Assignment", work.custom_paavu_assignment)
        delivery.assignment = assignment.name
        delivery.weaver = assignment.weaver
        if not assignment.weaver or not assignment.weaver_warehouse or not work.fg_warehouse:
            raise ValueError("Missing weaver, weaver warehouse or finished goods warehouse.")
        draft = transfer(work.company, work.production_item, serials, work.fg_warehouse,
                         assignment.weaver_warehouse)
        delivery.transfer_entry = draft.name
        delivery.status = "Created"
        message = (f"Paavu {', '.join(serials)} made for {assignment.supplier} "
                   f"(loom {assignment.loom_id}). Submit the transfer, then give it to the loom "
                   "when the current paavu finishes.")
    except Exception as error:
        frappe.db.rollback(save_point="paavu_draft")
        delivery.remarks = str(error) or "Could not prepare the transfer. Review the Work Order."
        message = f"Paavu {work.name} needs attention. {delivery.remarks}"
        frappe.log_error(title="Paavu Delivery needs attention", message=frappe.get_traceback())
    delivery.save(ignore_permissions=True)
    message_users(delivery, message)


def on_manufacture(doc, method=None):
    # Keep failures local to this hook. Never commit or roll back the manufacture itself.
    if doc.purpose != "Manufacture" or not doc.work_order:
        return
    try:
        frappe.db.savepoint("paavu_delivery_hook")
        work = frappe.get_doc("Work Order", doc.work_order)
        if work.custom_is_paavu_replacement:
            create_delivery(doc, work)
    except Exception:
        trace = frappe.get_traceback()
        try:
            frappe.db.rollback(save_point="paavu_delivery_hook")
            frappe.log_error(title="Paavu Delivery automation failed", message=trace)
        except Exception:
            frappe.logger("paavu_delivery").error(trace)
