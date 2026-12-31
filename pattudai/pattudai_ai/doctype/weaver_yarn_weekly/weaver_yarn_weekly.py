import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class WeaverYarnWeekly(Document):
    def validate(self):
        # Calendar weeks always begin on Monday.
        if getdate(self.week_start).weekday() != 0:
            frappe.throw("Week start must be a Monday.")


def on_doctype_update():
    # One position per source. Demo and Ledger must never overwrite each other.
    frappe.db.add_unique("Weaver Yarn Weekly", ["weaver", "raw_material", "week_start", "source"])
