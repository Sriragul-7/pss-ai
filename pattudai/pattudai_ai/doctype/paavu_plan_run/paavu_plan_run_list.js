frappe.listview_settings["Paavu Plan Run"] = {
    onload(list) {
        list.page.add_inner_button(__("Run Planner"), async () => {
            const result = await frappe.call({
                method: "pattudai.pattudai_ai.planner.run.run_planner",
                freeze: true,
                freeze_message: __("Simulating loom output…"),
            });
            if (result.message) frappe.set_route("Form", "Paavu Plan Run", result.message);
        });
    },
};
