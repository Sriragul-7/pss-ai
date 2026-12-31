frappe.listview_settings["Yarn Variance Run"] = {
    add_fields: ["overall_flag"],
    get_indicator(doc) {
        const colors = { Normal: "green", Watch: "orange", Investigate: "red" };
        return [__(doc.overall_flag), colors[doc.overall_flag], "overall_flag,=," + doc.overall_flag];
    },
    onload(list) {
        list.page.add_inner_button(__("Run Check"), async () => {
            const result = await frappe.call({
                method: "pattudai.pattudai_ai.yarn.run.run_check",
                freeze: true,
                freeze_message: __("Checking yarn usage…")
            });
            if (result.message) frappe.set_route("Form", "Yarn Variance Run", result.message);
        });
    }
};
