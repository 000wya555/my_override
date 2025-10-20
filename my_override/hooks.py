from __future__ import unicode_literals


app_name = "my_override"
app_title = "My Override"
app_publisher = "wya"
app_description = "meiyou "
app_email = "3369621172@qq.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "my_override",
# 		"logo": "/assets/my_override/logo.png",
# 		"title": "My Override",
# 		"route": "/my_override",
# 		"has_permission": "my_override.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/my_override/css/my_override.css"
# app_include_js = "/assets/my_override/js/my_override.js"

# include js, css files in header of web template
# web_include_css = "/assets/my_override/css/my_override.css"
# web_include_js = "/assets/my_override/js/my_override.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "my_override/public/scss/website"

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
# app_include_icons = "my_override/public/icons.svg"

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

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "my_override.utils.jinja_methods",
# 	"filters": "my_override.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "my_override.install.before_install"
# after_install = "my_override.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "my_override.uninstall.before_uninstall"
# after_uninstall = "my_override.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "my_override.utils.before_app_install"
# after_app_install = "my_override.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "my_override.utils.before_app_uninstall"
# after_app_uninstall = "my_override.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "my_override.notifications.get_notification_config"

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

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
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
# 		"my_override.tasks.all"
# 	],
# 	"daily": [
# 		"my_override.tasks.daily"
# 	],
# 	"hourly": [
# 		"my_override.tasks.hourly"
# 	],
# 	"weekly": [
# 		"my_override.tasks.weekly"
# 	],
# 	"monthly": [
# 		"my_override.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "my_override.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "my_override.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "my_override.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["my_override.utils.before_request"]
# after_request = ["my_override.utils.after_request"]

# Job Events
# ----------
# before_job = ["my_override.utils.before_job"]
# after_job = ["my_override.utils.after_job"]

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
# 	"my_override.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }


doc_events = {
    "Production Plan": {
        "before_save": "my_override.overrides.production_plan.before_save",
        "on_submit":   "my_override.overrides.production_plan.on_submit",
        "on_update":   "my_override.overrides.production_plan.update_so_delivery_status_from_pp",
        "on_cancel":   "my_override.overrides.production_plan.update_so_delivery_status_from_pp"
    },
    "Production invoices": {
    },
     "Sales Order": {
        "before_save": "my_override.overrides.sales_order.before_save",
        "on_update": "my_override.overrides.sales_order.on_update",
        "on_submit": "my_override.overrides.sales_order.on_submit",  # 确保这个指向正确的函数
        "on_cancel": "my_override.overrides.sales_order.on_cancel",   # 修改为指向on_cancel函数
        "on_trash": "my_override.overrides.sales_order.update_customer_unit_total"
    },
    "Customer": {
        "on_update": "my_override.overrides.customer.on_update"
    }
}

report_list = [
    "my_override.report.bom_demand_simulator_report.bom_demand_simulator_report"
]

doctype_js = {
    "Production Plan": "public/js/production_plan.js",
    "Customer": "public/js/customer.js",
    "Sales Order": "public/js/sales_order.js",
    "Production invoices": "public/js/production_invoices.js"
}


whitelisted_methods = {
    "my_override.overrides.production_plan.get_so_production_items": "my_override.overrides.production_plan.get_so_production_items",
    "my_override.overrides.sales_order.update_payment_status_manually": "my_override.overrides.sales_order.update_payment_status_manually",
    "my_override.overrides.production_invoices.write_to_so_now": "my_override.overrides.production_invoices.write_to_so_now",
    "my_override.overrides.production_invoices.deduct_stock": "my_override.overrides.production_invoices.deduct_stock"
}

