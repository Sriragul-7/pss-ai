from collections import Counter, defaultdict
from html import escape

import frappe
from frappe.utils import getdate

from . import config as cfg
from .analysis import analyse
from .ledger import histories, monday, sync_from_ledger


def recipients():
    # A manager who holds both roles receives only one notification per weaver.
    members = frappe.get_all("Has Role", filters={"parenttype": "User", "role": ["in", cfg.ROLES]},
                             pluck="parent")
    if not members:
        return []
    return frappe.get_all("User", filters={"enabled": 1, "name": ["in", members]}, pluck="name")


def notify(run):
    # Only desktop alerts. Avoid modifying existing Notification Settings or queuing email.
    flagged = defaultdict(list)
    for row in run.weavers:
        if row.flag == "Investigate":
            flagged[row.weaver].append(row)
    users = recipients()
    for weaver, rows in flagged.items():
        materials = ", ".join(row.raw_material for row in rows)
        label = "Yarn review"
        if any(row.source != "Ledger" for row in rows):
            label = "Demo data · Yarn review"
        subject = escape(f"{label} · Investigate {weaver} · {materials} · {run.name}")
        for user in users:
            log = frappe.get_doc(dict(doctype="Notification Log", type="Alert", subject=subject,
                                      for_user=user, from_user=frappe.session.user,
                                      document_type=run.doctype, document_name=run.name))
            log.db_insert()
            frappe.publish_realtime("notification", user=user, after_commit=True)


@frappe.whitelist(methods=["POST"])
def run_check():
    # The scheduled Administrator job and authorised managers use the same calculation.
    frappe.only_for(cfg.ROLES)
    current = sync_from_ledger()
    today = getdate()
    end = monday(today)
    rows = analyse(histories(current, end), end)
    counts = Counter(row["flag"] for row in rows)
    overall = "Normal"
    if counts["Investigate"]:
        overall = "Investigate"
    elif counts["Watch"]:
        overall = "Watch"
    total = sum(row["value_at_risk"] for row in rows)
    demo = [row for row in rows if row["source"] != "Ledger"]
    summary = (f"{counts['Investigate']} Investigate · {counts['Watch']} Watch · "
               f"{counts['Normal']} Normal. {cfg.WINDOW_WEEKS} complete weeks before {end}.")
    if demo:
        example_value = sum(row["value_at_risk"] for row in demo)
        summary += f" Includes {len(demo)} synthetic or mixed rows (₹{example_value:,.2f})."
    run = frappe.get_doc(dict(doctype="Yarn Variance Run", run_date=today,
                              window_weeks=cfg.WINDOW_WEEKS, summary=summary,
                              total_value_at_risk=total, overall_flag=overall, weavers=rows))
    run.insert(ignore_permissions=True)
    notify(run)
    return run.name
