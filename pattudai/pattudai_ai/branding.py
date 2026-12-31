import frappe
from frappe.utils.pdf import is_wkhtmltopdf_valid


def prepare_letterhead(doc, method, print_settings=None):
    # Unpatched wkhtmltopdf discards separate headers. Keep the branded header in the page body.
    if not print_settings or not print_settings.get("repeat_header_footer") or not doc.get("company"):
        return
    logo = frappe.get_cached_value("Company", doc.company, "company_logo")
    if logo == "/assets/pattudai/images/pattudai.svg" and not is_wkhtmltopdf_valid():
        print_settings.repeat_header_footer = 0
