frappe.query_reports["Weaver Performance"] = {
    filters: [
        {
            fieldname: "company", label: __("Company"), fieldtype: "Link",
            options: "Company", default: frappe.defaults.get_user_default("Company"), reqd: 1
        },
        {
            fieldname: "from_date", label: __("From Date"), fieldtype: "Date",
            default: frappe.datetime.add_days(frappe.datetime.get_today(), -55), reqd: 1
        },
        {
            fieldname: "to_date", label: __("To Date"), fieldtype: "Date",
            default: frappe.datetime.get_today(), reqd: 1
        },
        {
            fieldname: "weaver", label: __("Weaver"), fieldtype: "Link",
            options: "Weaver Profile",
            get_query() {
                return { filters: { company: frappe.query_report.get_filter_value("company") } };
            }
        },
        {
            fieldname: "loom_type", label: __("Loom Type"), fieldtype: "Select",
            options: ["", "Dropbox", "Underpick", "Dobby"]
        }
    ],
    formatter(value, row, column, data, default_formatter) {
        const formatted = default_formatter(value, row, column, data);
        const key = column.fieldname;
        if ((key === "rejection" && value > 5) ||
            (key === "on_target" && value < 80) ||
            (key === "utilization" && value < 70)) {
            return '<span style="color:var(--red-600)">' + formatted + '</span>';
        }
        return formatted;
    },
    after_datatable_render(table) {
        $(table.wrapper).off("click.weaver").on("click.weaver", ".dt-row[data-row-index]", function (event) {
            if ($(event.target).closest("a, input, button").length) return;
            const row = frappe.query_report.data[Number(this.dataset.rowIndex)];
            if (row) frappe.set_route("Form", "Weaver Profile", row.weaver);
        });
    }
};
