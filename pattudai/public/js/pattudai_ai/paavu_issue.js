(() => {
    const escape = frappe.utils.escape_html;

    async function loadDetails(frm, defaultRate = false) {
        const { weaver, loom_id, paavu_item, paavu_serial_no, docstatus } = frm.doc;
        const request = (frm.issueRequest || 0) + 1;
        frm.issueRequest = request;
        const box = frm.fields_dict.preview.$wrapper;
        box.empty();
        if (docstatus) {
            frm.set_df_property("loom_id", "options", ["", loom_id]);
            return;
        }
        if (!weaver) return;
        const { message: data } = await frappe.call({
            method: "pattudai.pattudai_ai.lifecycle.issue.preview",
            args: { weaver, loom_id, paavu_item }
        });
        if (request !== frm.issueRequest) return;
        frm.issueData = data;
        const looms = Object.keys(data.looms);
        frm.set_df_property("loom_id", "options", ["", ...looms]);
        if (!looms.length) {
            box.text(__("No active loom is free for this weaver."));
            return;
        }
        if (!data.saree) return;
        await frm.set_value("saree_item", data.saree);
        await frm.set_value("expected_sarees", data.capacity);
        if (defaultRate || !frm.doc.wage_rate) await frm.set_value("wage_rate", data.rate);
        if (!paavu_serial_no || request !== frm.issueRequest) return;
        const result = await frappe.db.get_value("Serial No", paavu_serial_no, "warehouse");
        if (request !== frm.issueRequest) return;
        const alreadyThere = result.message?.warehouse === data.warehouse;
        const movement = alreadyThere
            ? __("The paavu is already in the weaver warehouse. No paavu transfer is needed.")
            : __("Transfer one paavu to the weaver warehouse.");
        box.html(`<div style="margin:16px 0;padding:18px;border:1px solid #c9a24b;border-radius:10px;background:#fbf6ec;color:#42252b">
            <strong style="color:#7a1f2b">${__("What will be posted")} · பதிவு விவரம்</strong>
            <div style="margin:8px 0">${escape(data.warehouse)} · ${escape(loom_id)} · ${escape(paavu_serial_no)}</div>
            ${movement}<br>
            ${__("Send {0} cones and create a purchase order and subcontracting order for {1} sarees.", [data.cones, data.capacity])}
            <br>${__("Assign the paavu to loom {0}.", [escape(loom_id)])}
        </div>`);
    }

    async function reset(frm, keys) {
        frm.issueRequest = (frm.issueRequest || 0) + 1;
        frm.issueData = null;
        for (const field of keys) await frm.set_value(field, null);
        await frm.set_value({ saree_item: null, expected_sarees: 0, wage_rate: 0 });
        return loadDetails(frm, true);
    }

    frappe.ui.form.on("Paavu Issue", {
        setup(frm) {
            frm.set_query("weaver", () => ({ filters: { status: "Active" } }));
            frm.set_query("paavu_item", () => ({
                filters: {
                    item_code: ["like", "PAV-%"], disabled: 0,
                    custom_loom_type: frm.issueData?.looms[frm.doc.loom_id] || "__none__"
                }
            }));
            frm.set_query("paavu_serial_no", () => ({
                filters: {
                    item_code: frm.doc.paavu_item || "__none__", status: "Active",
                    warehouse: ["in", frm.issueData ? [frm.issueData.central, frm.issueData.warehouse] : ["__none__"]]
                }
            }));
        },
        refresh(frm) { return loadDetails(frm); },
        weaver(frm) { return reset(frm, ["loom_id", "paavu_item", "paavu_serial_no"]); },
        loom_id(frm) { return reset(frm, ["paavu_item", "paavu_serial_no"]); },
        paavu_item(frm) { return reset(frm, ["paavu_serial_no"]); },
        paavu_serial_no(frm) { return loadDetails(frm); }
    });
})();
