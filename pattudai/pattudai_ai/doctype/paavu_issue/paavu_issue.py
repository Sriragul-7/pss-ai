import frappe
from frappe.model.document import Document

from pattudai.pattudai_ai.lifecycle import issue


class PaavuIssue(Document):
    def validate(self):
        # Derive all protected values from site records on every save.
        self._posting_details = issue.validate_issue(self)

    def before_submit(self):
        # Undo partial postings even when an API caller catches the exception.
        frappe.db.savepoint("issue_posting")
        try:
            issue.post(self, *self._posting_details)
        except Exception:
            frappe.db.rollback(save_point="issue_posting")
            raise

    def before_cancel(self):
        # Check production before any reversal starts.
        issue.check_cancel(self)

    def on_cancel(self):
        # The cancelled voucher no longer blocks cancellation of its linked documents.
        issue.reverse(self)
