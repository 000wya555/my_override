from __future__ import unicode_literals
import frappe
from frappe.utils import nowdate

def on_update(doc, method):
    """客户更新后更新自定义时间字段并清理缓存"""
    # 更新自定义时间字段（只更新草稿状态的文档）
    if doc.docstatus == 0:
        frappe.db.set_value(
            "Customer", 
            doc.name, 
            "custom_last_updated", 
            nowdate(),  # 获取当前日期（格式：YYYY-MM-DD）
            update_modified=False  # 重要：避免触发循环更新
        )
    
    # 清理缓存（原有的功能保留）
    frappe.cache().hdel("customer_sales_orders", doc.name)