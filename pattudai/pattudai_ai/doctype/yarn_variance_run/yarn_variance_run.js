frappe.ui.form.on("Yarn Variance Run", {
    setup(frm) {
        const colors = { Normal: "green", Watch: "orange", Investigate: "red" };
        // Avoid suggesting an observed ratio when no consumption was posted.
        $(frm.wrapper).on("grid-row-render", (event, row) => {
            if (row.doc?.doctype !== "Yarn Variance Weaver" || row.doc.standard) return;
            for (const key of ["issue_ratio", "cover_weeks", "peer_z"]) {
                row.columns[key]?.static_area.text("—");
            }
        });
        const field = frappe.meta.get_docfield("Yarn Variance Weaver", "flag");
        field.formatter = value => {
            if (!colors[value]) return "";
            return `<span class="indicator-pill ${colors[value]}">${__(value)}</span>`;
        };
    },
    refresh(frm) {
        const colors = { Normal: "green", Watch: "orange", Investigate: "red" };
        frm.page.set_indicator(__(frm.doc.overall_flag), colors[frm.doc.overall_flag]);
    }
});
