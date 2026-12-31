import frappe
from frappe.utils import flt


def get_assignment_progress(assignment_name):
	"""Return loom progress details for a Paavu Loom Assignment (used in Jinja print format)."""
	if not assignment_name:
		return None

	return frappe.db.get_value(
		"Paavu Loom Assignment",
		assignment_name,
		["loom_id", "paavu_serial_no", "produced_qty", "capacity", "remaining_qty"],
		as_dict=True,
	)


def get_group_receipts(supplier, posting_date):
	"""Return all non-cancelled, non-return receipts for a supplier and posting date."""
	if not supplier or not posting_date:
		return []

	return frappe.get_all(
		"Subcontracting Receipt",
		filters={
			"supplier": supplier,
			"posting_date": posting_date,
			"docstatus": ["in", [0, 1]],
			"is_return": 0,
		},
		fields=["name", "docstatus"],
		order_by="name asc",
	)


def get_weekly_rows(receipt_name):
	"""Return combined paavu-linked rows for all receipts of the same weaver and date, sorted by loom ID."""
	if not receipt_name:
		return []

	info = frappe.db.get_value(
		"Subcontracting Receipt",
		receipt_name,
		["supplier", "posting_date"],
		as_dict=True,
	)
	if not info:
		return []

	receipt_names = [r.name for r in get_group_receipts(info.supplier, info.posting_date)]
	if not receipt_names:
		return []

	items = frappe.get_all(
		"Subcontracting Receipt Item",
		filters={
			"parent": ["in", receipt_names],
			"parenttype": "Subcontracting Receipt",
			"custom_paavu_assignment": ["is", "set"],
		},
		fields=[
			"parent",
			"item_code",
			"item_name",
			"qty",
			"rejected_qty",
			"service_cost_per_qty",
			"custom_paavu_assignment",
		],
	)

	rows = []
	for item in items:
		progress = get_assignment_progress(item.custom_paavu_assignment)
		qty = flt(item.qty)
		rejected_qty = flt(item.rejected_qty)
		wage_rate = flt(item.service_cost_per_qty)
		amount = qty * wage_rate

		rows.append(
			frappe._dict(
				loom_id=progress.loom_id if progress else "",
				paavu_serial_no=progress.paavu_serial_no if progress else "",
				item_name=item.item_name or item.item_code,
				qty=qty,
				rejected_qty=rejected_qty,
				wage_rate=wage_rate,
				amount=amount,
				produced_qty=(progress.produced_qty or 0) if progress else 0,
				capacity=(progress.capacity or 0) if progress else 0,
				remaining_qty=(progress.remaining_qty or 0) if progress else 0,
				receipt_name=item.parent,
			)
		)

	rows.sort(key=lambda r: (r.loom_id or "", r.paavu_serial_no or "", r.receipt_name or ""))
	return rows
