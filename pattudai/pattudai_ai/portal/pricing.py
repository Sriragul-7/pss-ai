from math import ceil, floor

import frappe
from frappe.utils import flt, today
from erpnext.accounts.doctype.pricing_rule.pricing_rule import get_pricing_rule_for_item


def slab_rate(customer, item, qty, base):
    # ERPNext selects the applicable customer, group, quantity and date rules.
    args = frappe._dict(
        doctype="Sales Order", transaction_type="selling", transaction_date=today(),
        company=customer.company, customer=customer.name, price_list=customer.default_price_list,
        currency=customer.currency, conversion_rate=1, plc_conversion_rate=1,
        item_code=item.item_code, item_group=item.item_group, uom=item.stock_uom,
        stock_uom=item.stock_uom, qty=qty, stock_qty=qty, conversion_factor=1,
        price_list_rate=base, rate=base, amount=flt(base) * qty,
    )
    details = get_pricing_rule_for_item(args)
    # ERPNext converts percentage discounts to a per-unit discount amount.
    rate = details.get("price_list_rate", base)
    if rate is None:
        return None
    return flt(rate - flt(details.get("discount_amount")), 2)


def slab_ladder(customer, item, base):
    # Probe only lot boundaries where a standard quantity rule can start or end.
    lot = item.lot
    breaks = {lot}
    rules = frappe.get_all("Pricing Rule", filters={"selling": 1, "disable": 0},
                           fields=["min_qty", "max_qty"])
    for rule in rules:
        if rule.min_qty:
            breaks.add(ceil(rule.min_qty / lot) * lot)
        if rule.max_qty:
            breaks.add((floor(rule.max_qty / lot) + 1) * lot)
    ladder = []
    for qty in sorted(breaks):
        if qty > item.maximum and qty != lot:
            continue
        rate = slab_rate(customer, item, qty, base)
        if not ladder or ladder[-1]["rate"] != rate:
            ladder.append({"qty": qty, "rate": rate})
    return ladder
