import frappe
from frappe import _
from frappe.utils import flt
from .sales_order import update_shipment_status

@frappe.whitelist()
def write_to_so_now(name):
    """
    把 Production invoices 的发货数据写入已提交的 Sales Order
    并手动触发发货状态更新
    """
    doc = frappe.get_doc('Production invoices', name)
    if not doc.sales_order:
        return '未指定销售订单'

    so = frappe.get_doc('Sales Order', doc.sales_order)

    # 1. 发货详情
    for row in doc.production_table:
        so.append('fahuoxiangqing_1', {
            'item_code'   : row.item_code,
            'planned_qty' : flt(row.planned_qty)
        })

    # 2. 快递单号
    for row in doc.kuaidi_1:
        so.append('kuaidi_1', {
            'kuaidi_1': row.kuaidi_1
        })

    # 3. 发货照片
    for row in doc.fahuozhaopian_1:
        so.append('fahuozhaopian_1', {
            'fahuozhaopian_1': row.fahuozhaopian_1
        })

    # 保存并更新发货状态
    so.flags.ignore_permissions = True
    so.save()
    update_shipment_status(so)

    return '已写入销售订单并更新发货状态：' + doc.sales_order


# ================== 追加：扣减库存 ==================
@frappe.whitelist()
def deduct_stock(name):
    """
    按钮：扣减生产表物料库存（直接扣 Bin.actual_qty）
    """
    doc = frappe.get_doc('Production invoices', name)

    for row in doc.production_table:
        item_code = row.item_code
        qty       = flt(row.planned_qty)
        if not qty or qty <= 0:
            continue

        warehouse = frappe.get_cached_value('Item', item_code, 'default_warehouse') or '产品仓 - W'

        bin = frappe.db.get_value('Bin',
                                  {'item_code': item_code, 'warehouse': warehouse},
                                  ['name', 'actual_qty'], as_dict=1)
        if not bin:
            frappe.throw(f'物料 {item_code} 在仓库 {warehouse} 无库存记录')

        if flt(bin.actual_qty) < qty:
            frappe.throw(f'物料 {item_code} 库存不足（需 {qty}，实 {bin.actual_qty}）')

        frappe.db.set_value('Bin', bin.name, 'actual_qty', flt(bin.actual_qty) - qty)

    #frappe.db.set_value('Production invoices', name, 'stock_deducted', 1)
    return '库存已扣减'