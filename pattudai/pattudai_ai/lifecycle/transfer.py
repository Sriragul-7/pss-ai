from erpnext.stock.doctype.stock_entry.stock_entry_utils import make_stock_entry


def transfer(company, item, serials, source, target, posting_date=None):
    # ERPNext builds a new outward Serial and Batch Bundle for these exact serials.
    entry = make_stock_entry(
        company=company, item_code=item, qty=len(serials), serial_no=serials,
        from_warehouse=source, to_warehouse=target, purpose="Material Transfer",
        posting_date=posting_date, do_not_save=True,
    )
    entry.from_warehouse = source
    entry.to_warehouse = target
    entry.insert()
    return entry
