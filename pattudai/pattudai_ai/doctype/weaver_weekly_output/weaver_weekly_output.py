import frappe
from frappe.model.document import Document
from frappe.utils import getdate


class WeaverWeeklyOutput(Document):
    def validate(self):
        # Each reporting period starts on a Monday.
        if getdate(self.week_start).weekday() != 0:
            frappe.throw("Week start must be a Monday.")


def on_doctype_update():
    # Loom IDs are local to a weaver. Keep demo and actual totals separate.
    frappe.db.add_unique("Weaver Weekly Output", ["weaver", "loom_id", "week_start", "source"])
