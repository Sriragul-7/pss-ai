frappe.ui.form.on("Weaver Profile", {
    refresh(frm) {
        if (!frm.is_new() && frm.doc.status === "Active" && frappe.model.can_create("Paavu Issue")) {
            frm.add_custom_button(__("Give Paavu"), () => {
                frappe.new_doc("Paavu Issue", { weaver: frm.doc.name });
            });
        }
    }
});
