app_name = "pattudai"
app_title = "Pattudai"
app_publisher = "	Sri Ragul"
app_description = "Weaver Production and Material Management"
app_email = "sriragul76@gmail.com"
app_license = "mit"

fixtures = [
    {"dt": "Custom Field", "filters": [["dt", "in", ["Item", "Work Order", "Subcontracting Receipt Item"]]]},
    {"dt": "Role", "filters": [["name", "like", "Pattudai%"]]},
    # ===== AI ROUND =====
    {"dt": "Module Def", "filters": [["name", "=", "Pattudai AI"]]},
]


doc_events = {
    "Subcontracting Receipt":{
        "before_submit":"pattudai.events.subcontracting_receipt.check_receipt",
        "on_submit": [
            "pattudai.events.subcontracting_receipt.update_production",
            # ===== AI ROUND =====
            "pattudai.pattudai_ai.weaver_slip.attach_pdf.on_submit_weaver_slip",
        ],
        "on_cancel":"pattudai.events.subcontracting_receipt.update_production"
    }
}

scheduler_events = {
	"daily": [
		"pattudai.utils.paavu_replacement.check_all"
	],
}

doctype_js = {
    "Supplier": "public/js/weekly_collection.js",
    # ===== AI ROUND =====
    "Subcontracting Receipt": "public/js/pattudai_ai/weaver_slip.js",
}

# ===== AI ROUND =====
jinja = {
    "methods": [
        "pattudai.pattudai_ai.weaver_slip.helpers.get_assignment_progress",
        "pattudai.pattudai_ai.weaver_slip.helpers.get_weekly_rows",
    ]
}


# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "pattudai",
# 		"logo": "/assets/pattudai/logo.png",
# 		"title": "Pattudai",
# 		"route": "/pattudai",
# 		"has_permission": "pattudai.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/pattudai/css/pattudai.css"
# app_include_js = "/assets/pattudai/js/pattudai.js"

# include js, css files in header of web template
# web_include_css = "/assets/pattudai/css/pattudai.css"
# web_include_js = "/assets/pattudai/js/pattudai.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "pattudai/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "pattudai/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "pattudai.utils.jinja_methods",
# 	"filters": "pattudai.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "pattudai.install.before_install"
# after_install = "pattudai.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "pattudai.uninstall.before_uninstall"
# after_uninstall = "pattudai.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "pattudai.utils.before_app_install"
# after_app_install = "pattudai.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "pattudai.utils.before_app_uninstall"
# after_app_uninstall = "pattudai.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "pattudai.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "pattudai.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"pattudai.tasks.all"
# 	],
# 	"daily": [
# 		"pattudai.tasks.daily"
# 	],
# 	"hourly": [
# 		"pattudai.tasks.hourly"
# 	],
# 	"weekly": [
# 		"pattudai.tasks.weekly"
# 	],
# 	"monthly": [
# 		"pattudai.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "pattudai.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "pattudai.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "pattudai.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "pattudai.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["pattudai.utils.before_request"]
# after_request = ["pattudai.utils.after_request"]

# Job Events
# ----------
# before_job = ["pattudai.utils.before_job"]
# after_job = ["pattudai.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"pattudai.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# ===== AI ROUND =====
doc_events.setdefault("*", {})["before_print"] = "pattudai.pattudai_ai.branding.prepare_letterhead"

# ===== AI ROUND =====
# The planner runs only on Mondays at midnight, in the site time zone.
scheduler_events.setdefault("cron", {}).setdefault("0 0 * * 1", []).append(
    "pattudai.pattudai_ai.planner.run.run_planner"
)

# ===== AI ROUND =====
# Compare the previous eight complete weeks each Monday at 06:00.
scheduler_events.setdefault("cron", {}).setdefault("0 6 * * 1", []).append(
    "pattudai.pattudai_ai.yarn.run.run_check"
)

# ===== AI ROUND =====
doc_events.setdefault("Stock Entry", {})["on_submit"] = "pattudai.pattudai_ai.lifecycle.delivery.on_manufacture"
doctype_js["Weaver Profile"] = "public/js/pattudai_ai/give_paavu.js"
doctype_js["Paavu Issue"] = "public/js/pattudai_ai/paavu_issue.js"
