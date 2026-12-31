import frappe

no_cache = 1


def get_context(context):
    # Keep the catalogue and CSRF token private to the signed-in session.
    if frappe.session.user == "Guest":
        frappe.local.flags.redirect_location = "/login?redirect-to=/saree-catalogue"
        raise frappe.Redirect
    context.token = frappe.sessions.get_csrf_token()
