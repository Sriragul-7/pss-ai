from datetime import timedelta

import frappe
from frappe.utils import getdate

from . import config as cfg
from .ledger import monday, movements, profiles, save_week


def demo_pairs():
    # Use real yarn codes and rates, but avoid contaminating active ledger pairs.
    people = profiles()
    yarns = set(frappe.get_all("Item", filters={"item_group": "Yarn"}, pluck="name"))
    rates = {}
    actual = set()
    for move in movements():
        if move.material in yarns:
            rates[move.material] = move.valuation_rate
            actual.add((move.weaver, move.material))
    if not rates:
        return []
    # Give comparable synthetic examples a common material wherever possible.
    pairs = []
    for index, person in enumerate(people):
        choices = [code for code in sorted(rates, reverse=True) if (person.name, code) not in actual]
        if choices:
            code = choices[0]
            pairs.append((person, code, rates[code], index))
    # Add one steady example for each remaining yarn.
    used = {code for _, code, _, _ in pairs}
    for code in sorted(set(rates) - used):
        for person in people:
            if (person.name, code) not in actual:
                pairs.append((person, code, rates[code], 0))
                break
    return pairs


def seed_demo_history(weeks=cfg.DEMO_WEEKS):
    # All quantities below are synthetic demonstrations, never real production evidence.
    weeks = int(weeks)
    end = monday(getdate())
    pairs = demo_pairs()
    for person, code, rate, scenario in pairs:
        balance = 10.0
        if scenario == 2:
            balance = 26.0
        for index in range(weeks):
            start = end - timedelta(weeks=weeks - index)
            standard = 10.0
            issued = 10.3
            adjustment = 0.0
            if scenario == 1:
                # Stable four-week baseline, followed by a sustained increase.
                issued += 0.4 * max(0, index - cfg.BASELINE_WEEKS + 1)
            elif scenario == 2:
                issued = 10.6  # Growing cover without an abrupt change in ratio.
            elif scenario == 3:
                adjustment = -0.8  # Repeated synthetic physical count shortages.
            balance += issued - standard + adjustment
            values = dict(issued_qty=round(issued, 6), standard_qty=standard,
                          balance_qty=round(balance, 6), adjustment_qty=adjustment, valuation_rate=rate)
            save_week(person, code, start, "Demo", values)
    return len(pairs) * weeks


def clear_demo_history():
    # This filter must never include Ledger rows.
    filters = {"source": "Demo"}
    count = frappe.db.count(cfg.WEEKLY, filters)
    frappe.db.delete(cfg.WEEKLY, filters)
    return count
