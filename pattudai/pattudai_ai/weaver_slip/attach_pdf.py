import re

from bs4 import BeautifulSoup
import frappe
from frappe.utils.pdf import get_pdf

from pattudai.pattudai_ai.weaver_slip.helpers import get_group_receipts, get_weekly_rows

PRINT_FORMAT_NAME = "Weaver Receipt Tamil"


def has_paavu_assignment(doc):
	"""Return True if at least one receipt item links to a Paavu Loom Assignment."""
	return any(row.custom_paavu_assignment for row in (doc.items or []))


def _safe_filename(supplier, posting_date):
	"""Build Weaver-Receipt-<supplier>-<date>.pdf using only letters, digits, and hyphens."""
	clean_supplier = re.sub(r"[^A-Za-z0-9]+", "-", str(supplier)).strip("-") or "Weaver"
	clean_date = re.sub(r"[^0-9-]+", "-", str(posting_date)).strip("-")
	return f"Weaver-Receipt-{clean_supplier}-{clean_date}.pdf"


def on_submit_weaver_slip(doc, method=None):
	"""After submit, queue combined weekly PDF generation without blocking submit."""
	try:
		if not has_paavu_assignment(doc):
			return

		frappe.enqueue(
			"pattudai.pattudai_ai.weaver_slip.attach_pdf.generate_and_attach_pdf",
			receipt_name=doc.name,
			enqueue_after_commit=True,
		)
	except Exception:
		frappe.log_error(
			frappe.get_traceback(),
			f"Failed to enqueue Weaver Receipt PDF for {doc.name}",
		)


def _strip_web_chrome(html):
	"""Remove external stylesheet links and browser print toolbar for offline wkhtmltopdf."""
	soup = BeautifulSoup(html, "html.parser")
	for tag in soup.select('link[rel="stylesheet"], .action-banner'):
		tag.decompose()
	return str(soup)


def generate_and_attach_pdf(receipt_name):
	"""Render the combined weekly PDF once when all group receipts are submitted and attach to each."""
	try:
		info = frappe.db.get_value(
			"Subcontracting Receipt",
			receipt_name,
			["supplier", "posting_date"],
			as_dict=True,
		)
		if not info:
			return []

		group = get_group_receipts(info.supplier, info.posting_date)
		if not group:
			return []

		# Wait until every receipt for this weaver and date is submitted.
		if any(r.docstatus == 0 for r in group):
			return []

		if not get_weekly_rows(receipt_name):
			return []

		file_name = _safe_filename(info.supplier, info.posting_date)

		html = frappe.get_print(
			"Subcontracting Receipt",
			receipt_name,
			print_format=PRINT_FORMAT_NAME,
			as_pdf=False,
			no_letterhead=1,
		)
		html = _strip_web_chrome(html)

		pdf_bytes = get_pdf(
			html,
			options={
				"page-size": "A4",
				"orientation": "Portrait",
				"margin-top": "8mm",
				"margin-bottom": "8mm",
				"margin-left": "8mm",
				"margin-right": "8mm",
			},
		)

		attached = []
		for receipt in group:
			existing = frappe.get_all(
				"File",
				filters={
					"attached_to_doctype": "Subcontracting Receipt",
					"attached_to_name": receipt.name,
					"file_name": file_name,
				},
				pluck="name",
			)
			for old_file in existing:
				frappe.delete_doc("File", old_file, ignore_permissions=True)

			file_doc = frappe.get_doc(
				{
					"doctype": "File",
					"file_name": file_name,
					"attached_to_doctype": "Subcontracting Receipt",
					"attached_to_name": receipt.name,
					"is_private": 1,
					"content": pdf_bytes,
				}
			)
			file_doc.save(ignore_permissions=True)
			attached.append(file_doc.name)

		return attached
	except Exception:
		frappe.log_error(
			frappe.get_traceback(),
			f"Failed to generate Weaver Receipt PDF for {receipt_name}",
		)
		return []
