from datetime import timedelta
from random import Random

import frappe
from frappe.utils import getdate

from . import config as cfg
from .history import monday, running_assignments, save_week
from .output_model import festival_factor


def seed_demo_history(weeks=cfg.HISTORY_WEEKS):
    # Synthetic demonstration data only. Always write to the separate Demo source.
    weeks = int(weeks)
    end = monday(getdate())
    seen = set()
    for loom in running_assignments():
        key = (loom.weaver, loom.loom_id)
        if key in seen:
            continue
        index = len(seen)
        seen.add(key)
        for ago in range(weeks, 0, -1):
            week = end - timedelta(weeks=ago)
            rng = Random(f"{cfg.DEMO_SEED}:{key}:{week}")
            mean = 14 + 2 * (index % 5)
            noise = 1 + index % 4
            if index == 1:
                mean = 9 + ago  # Declining output toward the present.
                noise = 0.7
            if index == 2:
                mean *= festival_factor(week)
            if index == 7:
                noise = 7
            pieces = max(0, round(rng.gauss(mean, noise)))
            save_week(loom, week, "Demo", pieces)
    return len(seen) * weeks


def clear_demo_history():
    # Never remove any Receipts rows.
    filters = {"source": "Demo"}
    count = frappe.db.count("Weaver Weekly Output", filters)
    frappe.db.delete("Weaver Weekly Output", filters)
    return count
