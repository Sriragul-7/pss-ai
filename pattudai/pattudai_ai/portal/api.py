from erpnext.selling.doctype.sales_order.sales_order import SalesOrder
import frappe
from html import escape
from frappe.utils import add_months, cint, flt, getdate, today
from erpnext.selling.doctype.customer.customer import get_credit_limit, get_customer_outstanding
from .pricing import slab_ladder, slab_rate

from .availability import FINISHED_WAREHOUSE, preview_ranges, production, promise

MINIMUM_ORDER = 24


def account():
    # Never accept a customer identity from the browser.
    links = frappe.get_all("Portal User", filters={
        "parenttype": "Customer", "parentfield": "portal_users", "user": frappe.session.user
    }, pluck="parent")
    if len(set(links)) != 1 or frappe.session.user == "Guest":
        frappe.throw("Please ask Pattudai to link your login to one customer.", frappe.PermissionError)
    customer = frappe.db.get_value("Customer", {"name": links[0], "disabled": 0},
                                   ["name", "default_price_list"], as_dict=True)
    if not customer:
        frappe.throw("Your customer account is inactive.", frappe.PermissionError)
    if not customer.default_price_list:
        customer.default_price_list = frappe.db.get_single_value("Selling Settings", "selling_price_list")
    customer.currency = frappe.db.get_value("Price List", {
        "name": customer.default_price_list, "selling": 1, "enabled": 1
    }, "currency")
    if not customer.currency:
        frappe.throw("Please ask Pattudai to configure your selling price list.")
    customer.company = frappe.db.get_value('Warehouse', FINISHED_WAREHOUSE, 'company')
    return customer


def designs():
    # Restrict all three endpoints to enabled finished sarees.
    items = frappe.get_all("Item", filters={"item_code": ["like", "SAR-%"], "disabled": 0,
                                           "is_sales_item": 1, "has_variants": 0},
                          fields=["item_code", "item_name", "item_group", "image", "stock_uom", "min_order_qty"],
                          order_by="item_name")
    for item in items:
        item.lot = cint(item.min_order_qty) or 6
    return items


def rate_for(customer, item):
    # Prefer this customer's rate, then an unrestricted rate on the same list.
    prices = frappe.get_all("Item Price", filters={
        "price_list": customer.default_price_list, "item_code": item.item_code,
        "selling": 1, "uom": item.stock_uom, "currency": customer.currency,
    }, fields=["customer", "valid_from", "valid_upto", "price_list_rate", "batch_no"],
        order_by="valid_from desc, modified desc")
    current = today()
    general = None
    for price in prices:
        if price.batch_no or (price.valid_from and str(price.valid_from) > current):
            continue
        if price.valid_upto and str(price.valid_upto) < current:
            continue
        if price.customer == customer.name:
            return price.price_list_rate
        if not price.customer and general is None:
            general = price.price_list_rate
    return general


def quantity(value):
    # Reject fractional values and repeated lines whose total exceeds 500.
    if not str(value).isascii() or not str(value).isdigit() or not 1 <= int(value) <= 500:
        frappe.throw("Quantity must be a whole number from 1 to 500.")
    return int(value)


@frappe.whitelist()
def get_catalogue(search="", group="", only_available=0, offline_preview=0):
    # The initial badges describe the first lot.
    customer = account()
    result = []
    for item in designs():
        if group and group != item.item_group:
            continue
        if search and search.lower() not in (item.item_name + " " + item.item_code).lower():
            continue
        if cint(offline_preview):
            item.previews = preview_ranges(item.item_code)
            for change in item.previews:
                if item.lot <= change["through"]:
                    item.update(change["estimate"])
                    break
        else:
            item.update(promise(item.item_code, item.lot))
        if cint(only_available) and item.status != "Available now":
            continue
        if not (item.image or "").startswith(("/files/", "/private/files/")):
            item.image = None
        item.slabs = slab_ladder(customer, item, rate_for(customer, item))
        item.rate = item.slabs[0]['rate']
        item.currency = customer.currency
        result.append(item)
    return result


@frappe.whitelist()
def get_availability(item_code, qty):
    # Do not expose unrelated stock items.
    customer = account()
    for item in designs():
        if item.item_code == item_code:
            qty = quantity(qty)
            result = promise(item_code, qty)
            result["rate"] = slab_rate(customer, item, qty, rate_for(customer, item))
            return result
    return None


def credit(customer):
    # Use ERPNext's credit policy and outstanding balance, including submitted orders.
    limit = get_credit_limit(customer.name, customer.company)
    outstanding = flt(get_customer_outstanding(customer.name, customer.company))
    available = None
    if limit:
        available = limit - outstanding
    return dict(limit=limit, outstanding=outstanding, available=available)


@frappe.whitelist()
def buyer_summary():
    # Keep history scoped to this buyer and company. Drafts are requests, not purchases.
    customer = account()
    result = credit(customer)
    filters = dict(customer=customer.name, company=customer.company, docstatus=0)
    result["requests"] = frappe.db.count("Sales Order", filters)
    filters["docstatus"] = 1
    last = frappe.get_all("Sales Order", filters=filters, fields=["name", "transaction_date"],
                          order_by="transaction_date desc, creation desc", limit=1)
    previous = {}
    last_date = None
    if last:
        last_date = last[0].transaction_date
        lines = frappe.get_all("Sales Order Item", filters={"parent": last[0].name},
                               fields=["item_code", "qty"])
        for line in lines:
            if line.item_code and line.item_code.startswith("SAR-"):
                previous[line.item_code] = previous.get(line.item_code, 0) + line.qty

    usual = frappe.db.sql("""
        SELECT i.item_code, SUM(i.qty) AS pieces
        FROM `tabSales Order` o JOIN `tabSales Order Item` i ON i.parent = o.name
        WHERE o.customer = %s AND o.company = %s AND o.docstatus = 1
          AND o.transaction_date BETWEEN %s AND %s AND i.item_code LIKE 'SAR-%%'
        GROUP BY i.item_code ORDER BY pieces DESC, i.item_code LIMIT 5
    """, (customer.name, customer.company, add_months(today(), -6), today()), as_dict=True)
    result.update(customer=customer.name, currency=frappe.db.get_value("Company", customer.company,
                  "default_currency"), minimum=MINIMUM_ORDER, last_date=last_date,
                  previous=previous, usual=[row.item_code for row in usual])
    return result


@frappe.whitelist(methods=["POST"])
def request_order(cart_json, po_no="", preferred_date=None, delivery_notes=""):
    # Combine duplicate lines before checking lots, price breaks and booking limits.
    customer = account()
    items = {item.item_code: item for item in designs()}
    quantities = {}
    for line in frappe.parse_json(cart_json):
        code = line.get("item_code")
        if code in items:
            total = quantities.get(code, 0) + quantity(line.get("qty"))
            quantities[code] = quantity(total)
    if sum(quantities.values()) < MINIMUM_ORDER:
        frappe.throw(f"Minimum order: {MINIMUM_ORDER} pieces.")

    order = StudioOrder({"doctype": "Sales Order", "order_type": "Sales", "transaction_date": today()})
    order.customer = customer.name
    order.company = customer.company
    order.selling_price_list = customer.default_price_list
    order.currency = customer.currency
    order.party_account_currency = account_currency(customer.name, order.company)
    order.po_no = po_no
    order.ignore_pricing_rule = 1
    dates = []
    total = 0
    # Always lock in the same order when two shops select several designs.
    for code in sorted(quantities):
        item = items[code]
        qty = quantities[code]
        if qty % item.lot:
            frappe.throw(f"{code}: enter multiples of {item.lot} pieces.")
        estimate = promise(code, qty, production(code, booking=True))
        if qty > estimate["maximum"]:
            frappe.throw(f"{code}: maximum request is {estimate['maximum']} pieces. Please reduce the quantity.")
        dates.append(estimate["promise_date"])
        rate = slab_rate(customer, item, qty, rate_for(customer, item))
        total += qty * flt(rate)
        order.append("items", {"item_code": code, "qty": qty, "uom": item.stock_uom,
                               "warehouse": FINISHED_WAREHOUSE, "rate": rate or 0,
                               "price_list_rate": rate or 0, "delivery_date": estimate["promise_date"]})

    # ERPNext sets the header date to the latest line. Preserve the buyer's preference in terms.
    order.delivery_date = max(dates)
    preferred = getdate(preferred_date or order.delivery_date)
    if preferred < getdate(order.delivery_date):
        frappe.throw(f"Choose a delivery date on or after {order.delivery_date}.")
    remarks = ["Placed via Saree Studio portal", f"Preferred delivery date: {preferred}"]
    if delivery_notes:
        remarks.append("Delivery notes: " + escape(delivery_notes))
    available = credit(customer)["available"]
    over = available is not None and total > available
    if over:
        remarks.append("Over credit limit")
    order.terms = "<br>".join(remarks)
    order.insert(ignore_permissions=True)
    order.add_comment("Comment", order.terms)
    return dict(order_name=order.name, promise_date=order.delivery_date, over_credit=over)


class StudioOrder(SalesOrder):
    def set_missing_item_details(self, for_validate=False):
        # Supply catalogue fields directly. Website users lack Desk Item and Bin access.
        # Standard Sales Order validation and totals still run on insert.
        for line in self.items:
            item = frappe.db.get_value("Item", line.item_code,
                                       ["item_name", "description", "stock_uom", "item_group"], as_dict=True)
            line.item_name = item.item_name
            line.description = item.description or item.item_name
            line.item_group = item.item_group
            line.stock_uom = item.stock_uom
            line.conversion_factor = 1
            line.stock_qty = line.qty

    def validate_currency(self):
        # Check the resolved currency without exposing ledger accounts to website users.
        if self.party_account_currency not in (self.company_currency, self.currency):
            frappe.throw("The price list currency does not match your account.")


def account_currency(customer, company):
    # Follow ERPNext's ledger, party, group and company receivable defaults.
    from erpnext.accounts.party import get_party_gle_currency

    currency = get_party_gle_currency("Customer", customer, company)
    if currency:
        return currency
    group = frappe.db.get_value("Customer", customer, "customer_group")
    for kind, name in [("Customer", customer), ("Customer Group", group)]:
        account = frappe.db.get_value("Party Account", {
            "parenttype": kind, "parent": name, "company": company
        }, "account")
        if account:
            return frappe.db.get_value("Account", account, "account_currency")
    account = frappe.db.get_value("Company", company, "default_receivable_account")
    return frappe.db.get_value("Account", account, "account_currency")
