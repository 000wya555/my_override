import frappe
from frappe import _
from frappe.utils import flt

def before_save(doc, method=None):
    """计算每日金额 = 总金额 / 时间段"""
    if doc.technical_support == "分期付款" and doc.time_1:
        doc.amount_2 = flt(doc.amount_1) / flt(doc.time_1)
    else:
        doc.amount_2 = 0

def on_update(doc, method=None):
    """处理销售订单更新事件"""
    update_payment_total(doc)
    update_payment_status(doc)
    update_shipment_status(doc) 
    save_to_simple_info(doc)  

def on_submit(doc, method=None):
    """销售订单提交时的处理"""
    update_customer_unit_total(doc)
    link_order_to_customer(doc)
    update_payment_total(doc)
    update_payment_status(doc)
    update_shipment_status(doc)
    save_to_simple_info(doc)  

def on_cancel(doc, method=None):
    """销售订单取消时的处理"""
    update_customer_unit_total(doc)
    unlink_order_from_customer(doc)
    update_payment_status(doc)

def on_trash(doc, method=None):
    """销售订单删除时的处理"""
    delete_simple_info_record(doc)  

def save_to_simple_info(doc):
    """
    保存数据到独立表 Sales Order Simple Info
    只有在选择了分期付款时才保存
    """
    if not hasattr(doc, 'technical_support') or doc.technical_support != "分期付款":
        delete_simple_info_record(doc)
        return
    
    required_fields = ['name_1', 'contact_method_1', 'time_1', 
                      'amount_1', 'amount_2','equipment_number_1', 'remarks_1']
    
    if not all(hasattr(doc, field) for field in required_fields):
        return
    
    save_data = {
        'name_1': doc.name_1 or '',
        'contact_method_1': doc.contact_method_1 or '',
        'time_1': doc.time_1 or 0,
        'amount_1': doc.amount_1 or 0,
        'amount_2': doc.amount_2 or 0,
        'equipment_number_1': doc.equipment_number_1 or '',
        'remarks_1': doc.remarks_1 or ''
    }
    
    if frappe.db.exists('Sales Order Simple Info', {'sales_order': doc.name}):
        frappe.db.set_value('Sales Order Simple Info', 
                          {'sales_order': doc.name},
                          save_data)
    else:
        simple_info = frappe.get_doc({
            'doctype': 'Sales Order Simple Info',
            'sales_order': doc.name,
            **save_data
        })
        simple_info.insert(ignore_permissions=True)

def delete_simple_info_record(doc):
    if frappe.db.exists('Sales Order Simple Info', {'sales_order': doc.name}):
        frappe.delete_doc('Sales Order Simple Info', 
                         {'sales_order': doc.name}, 
                         ignore_permissions=True)

def update_payment_total(doc, method=None):
    if not hasattr(doc, 'custom_payment_details') or frappe.flags.in_import:
        return
    
    total_payment = 0.0
    for payment in doc.custom_payment_details:
        if payment.payment_amount:
            total_payment += flt(payment.payment_amount)
    
    if doc.paid_1 != total_payment:
        doc.paid_1 = total_payment
        frappe.db.set_value('Sales Order', doc.name, 'paid_1', total_payment, update_modified=False)

def update_payment_status(doc, method=None):

    if not hasattr(doc, 'grand_total') or not hasattr(doc, 'paid_1') or frappe.flags.in_import:
        return
    
    grand_total = flt(doc.grand_total)
    paid_amount = flt(doc.paid_1)
    
    if paid_amount <= 0:
        new_status = "未付款"
    elif paid_amount < grand_total:
        new_status = "部分付款"
    elif paid_amount >= grand_total:
        new_status = "已付款"
    else:
        new_status = "未付款"
    
    if hasattr(doc, 'payment_status_1') and doc.payment_status_1 != new_status:
        doc.payment_status_1 = new_status
        frappe.db.set_value('Sales Order', doc.name, 'payment_status_1', new_status, update_modified=False)

def update_customer_unit_total(doc, method=None):

    if not doc.customer or frappe.flags.in_import:
        return

    total_qty = get_total_unit_count(doc.customer)
    
    try:
        frappe.db.set_value(
            'Customer', 
            doc.customer, 
            'total_unit_count',
            total_qty,
            update_modified=False
        )
    except Exception as e:
        frappe.log_error(f"更新客户 {doc.customer} 的销售台数失败: {e}", "update_customer_unit_total")

def link_order_to_customer(doc):

    if not doc.customer or doc.docstatus != 1:
        return
    
    try:
        customer = frappe.get_doc("Customer", doc.customer)
        
        existing_orders = [row.sales_order for row in customer.get("sales_order", [])]
        if doc.name in existing_orders:
            return
        
        row = customer.append("sales_order", {})
        row.sales_order = doc.name
        row.amount = doc.grand_total
        row.order_time = doc.transaction_date
        
        customer.save(ignore_permissions=True, ignore_version=True)
        frappe.msgprint(_("已自动关联到客户 {} 的订单列表中").format(doc.customer))
        
    except Exception as e:
        frappe.log_error(f"自动关联订单到客户失败: {e}", "link_order_to_customer")

def unlink_order_from_customer(doc):

    if not doc.customer:
        return
    
    try:
        customer = frappe.get_doc("Customer", doc.customer)
        
        orders_to_remove = []
        for i, row in enumerate(customer.get("sales_order", [])):
            if row.sales_order == doc.name:
                orders_to_remove.append(i)
        
        for i in sorted(orders_to_remove, reverse=True):
            customer.remove(customer.sales_order[i])
        
        if orders_to_remove:
            customer.save(ignore_permissions=True, ignore_version=True)
            frappe.msgprint(_("已从客户 {} 的订单列表中移除").format(doc.customer))
            
    except Exception as e:
        frappe.log_error(f"从客户移除订单关联失败: {e}", "unlink_order_from_customer")

def get_total_unit_count(customer_name):

    total_qty_result = frappe.db.sql("""
        SELECT SUM(soi.qty)
        FROM `tabSales Order Item` AS soi
        INNER JOIN `tabSales Order` AS so ON soi.parent = so.name
        WHERE soi.parentfield = 'items'
        AND soi.uom = '台'
        AND so.docstatus = 1
        AND so.customer = %s
    """, (customer_name), as_dict=0)
    
    return flt(total_qty_result[0][0]) if total_qty_result else 0.0

@frappe.whitelist()
def update_all_customers_unit_total():

    customers = frappe.get_all('Customer', pluck='name')
    for customer in customers:
        total_qty = get_total_unit_count(customer)
        frappe.db.set_value('Customer', customer, 'total_unit_count', total_qty, update_modified=False)
    frappe.msgprint(f"已批量更新 {len(customers)} 个客户的销售台数总计")

@frappe.whitelist()
def get_simple_info(sales_order):
    """获取独立表数据API"""
    try:
        return frappe.get_doc('Sales Order Simple Info', {'sales_order': sales_order})
    except frappe.DoesNotExistError:
        return None

@frappe.whitelist()
def get_all_simple_info(filters=None):
    """获取所有独立表数据API"""
    if filters:
        filters = frappe.parse_json(filters)
    else:
        filters = {}
    
    return frappe.get_all('Sales Order Simple Info', 
                         filters=filters,
                         fields=['sales_order', 'name_1', 'contact_method_1', 
                                 'time_period_1', 'amount_1', 'equipment_number_1', 
                                 'remarks_1', 'creation'])


@frappe.whitelist()
def create_pd_min(sales_order, production_table):
    production_table = frappe.parse_json(production_table)

    pd = frappe.new_doc('Production invoices')
    pd.sales_order = sales_order

    for r in production_table:
        item_code = r.get('item_code')
        qty       = int(r.get('planned_qty'))
        uom       = r.get('uom') or frappe.db.get_value('Item', item_code, 'stock_uom')  # 兜底读默认

        pd.append('production_table', {
            'item_code'   : item_code,
            'planned_qty' : qty,
            'uom'         : uom
        })

    pd.insert(ignore_permissions=True)
    return pd.name



def update_shipment_status(doc):
    frappe.logger().info(f"[update_shipment_status] 开始检查，doc={doc.name}")
    if not hasattr(doc, 'items') or not hasattr(doc, 'fahuoxiangqing_1'):
        return

    from collections import defaultdict

    # 构建 items 的物料+数量映射
    items_dict = defaultdict(int)
    for item in doc.items:
        items_dict[item.item_code] += int(item.qty or 0)

    # 构建发货详情的物料+数量映射
    fahuo_dict = defaultdict(int)
    for fahuo in doc.fahuoxiangqing_1:
        fahuo_dict[fahuo.item_code] += int(fahuo.planned_qty or 0)

    # 比较状态
    if not fahuo_dict:
        new_status = "未发货"
    elif items_dict == fahuo_dict:
        new_status = "已发货"
    else:
        new_status = "部分发货"

    # 更新字段（避免重复写库）
    if hasattr(doc, 'shipment_status_1') and doc.shipment_status_1 != new_status:
        doc.shipment_status_1 = new_status
        frappe.db.set_value('Sales Order', doc.name, 'shipment_status_1', new_status, update_modified=False)