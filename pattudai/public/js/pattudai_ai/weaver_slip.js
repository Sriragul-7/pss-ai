frappe.ui.form.on("Subcontracting Receipt", {
    refresh(frm) {
        if (frm.is_new()) {
            return;
        }

        const has_assignment = (frm.doc.items || []).some(
            (row) => row.custom_paavu_assignment
        );
        if (!has_assignment) {
            return;
        }

        frm.add_custom_button(__("Print Weaver Slip"), function () {
            const url =
                "/printview?doctype=" +
                encodeURIComponent(frm.doc.doctype) +
                "&name=" +
                encodeURIComponent(frm.doc.name) +
                "&format=" +
                encodeURIComponent("Weaver Receipt Tamil") +
                "&no_letterhead=1";
            window.open(url, "_blank");
        });
    },
});
