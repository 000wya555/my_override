import frappe
from frappe import _
from erpnext.stock.stock_ledger import make_sl_entries
from frappe.utils import nowdate, nowtime
from frappe import whitelist

# ── 1. 保存前库存校验 ----------------------------
def before_save(doc, method=None):
    for po_item in doc.get("po_items", []):
        bom = frappe.get_cached_doc("BOM", po_item.bom_no)
        multiplier = po_item.planned_qty / bom.quantity
        for rm in bom.items:
            required = rm.qty * multiplier
            warehouse = rm.source_warehouse or po_item.warehouse
            available = frappe.db.sql("""
                SELECT COALESCE(SUM(actual_qty), 0)
                FROM `tabBin`
                WHERE item_code = %s AND warehouse = %s
            """, (rm.item_code, warehouse))[0][0] or 0.0

            planned_for_production = frappe.db.sql("""
                SELECT COALESCE(SUM(po_item.planned_qty * bom_item.qty), 0)
                FROM `tabProduction Plan Item` po_item
                JOIN `tabBOM` bom ON po_item.bom_no = bom.name
                JOIN `tabBOM Item` bom_item ON bom.name = bom_item.parent
                WHERE bom_item.item_code = %s AND po_item.warehouse = %s
                AND po_item.docstatus = 0
            """, (rm.item_code, warehouse))[0][0] or 0.0

            if required > available - planned_for_production:
                frappe.throw(
                    _("Row #{0}: 物料 {1} 库存不足 ({2} < {3})").format(
                        po_item.idx, rm.item_code,
                        available - planned_for_production, required
                    )
                )

# ── 2. 提交时扣库存并更新状态 --------------------
def on_submit(doc, method=None):
    # ① 扣库存
    sl_entries = []
    for po_item in doc.get("po_items", []):
        bom = frappe.get_cached_doc("BOM", po_item.bom_no)
        multiplier = po_item.planned_qty / bom.quantity
        for rm in bom.items:
            required = rm.qty * multiplier
            warehouse = rm.source_warehouse or po_item.warehouse
            sl_entries.append(frappe._dict(
                item_code=rm.item_code,
                warehouse=warehouse,
                actual_qty=-required,
                voucher_type=doc.doctype,
                voucher_no=doc.name,
                company=doc.company,
                posting_date=nowdate(),
                posting_time=nowtime(),
            ))
    if sl_entries:
        make_sl_entries(sl_entries)

    # ② 更新发货状态
    update_so_delivery_status_from_pp(doc, method)
    
    # ③ 同步生产计划到销售订单
    sync_production_to_so(doc)

# ── 3. 更新/取消时刷新状态 -----------------------
def on_update(doc, method=None):
    update_so_delivery_status_from_pp(doc, method)
    sync_production_to_so(doc)

def on_cancel(doc, method=None):
    update_so_delivery_status_from_pp(doc, method)
    sync_production_to_so(doc)

# ── 4. 发货状态计算 ------------------------------
def update_so_delivery_status_from_pp(doc, method):
    so_list = {row.sales_order for row in doc.po_items if row.sales_order}
    for so_name in so_list:
        so = frappe.get_doc("Sales Order", so_name)
        if so.docstatus != 1:
            continue

        all_zero  = True
        all_match = True
        for item in so.items:
            pp_qty = item.production_plan_qty or 0
            if pp_qty != 0:
                all_zero = False
            if abs(pp_qty - item.qty) > 0.0001:
                all_match = False

        status = (
            "未发货" if all_zero else
            "已发货" if all_match else
            "未完全发货"
        )
        so.db_set("custom_delivery_status", status)

# ── 5. 获取生产计划项 ----------------------------
@whitelist()
def get_so_production_items(sales_order_name):
    """获取销售订单关联的生产计划项"""
    try:
        return frappe.db.sql("""
            SELECT 
                ppi.item_code,
                ppi.planned_qty,
                ppi.planned_start_date as delivery_time,
                ppi.stock_uom as uom,
                pp.name as production_plan
            FROM `tabProduction Plan Item` ppi
            JOIN `tabProduction Plan` pp ON ppi.parent = pp.name
            WHERE pp.sales_order = %s AND pp.docstatus = 1
            ORDER BY ppi.planned_start_date
        """, sales_order_name, as_dict=1)
    except Exception as e:
        frappe.log_error(f"获取生产计划项失败: {str(e)}")
        return []

# ── 6. 同步生产计划到销售订单 --------------------
def sync_production_to_so(doc):
    """同步生产计划到关联的销售订单"""
    so_list = {row.sales_order for row in doc.po_items if row.sales_order}
    for so_name in so_list:
        so = frappe.get_doc("Sales Order", so_name)
        
        # 清除现有生产计划项
        so.set("custom_production_items", [])
        
        # 添加新的生产计划项
        for po_item in doc.po_items:
            if po_item.sales_order == so_name:
                so.append("custom_production_items", {
                    "item_code": po_item.item_code,
                    "planned_qty": po_item.planned_qty,
                    "delivery_time": po_item.planned_start_date,
                    "uom": po_item.stock_uom,
                    "production_plan": doc.name
                })
        
        # 更新生产状态
        update_production_status(so)
        so.save(ignore_permissions=True)
        frappe.db.commit()

def update_production_status(so):
    """更新销售订单的生产状态"""
    if not so.get("custom_production_items"):
        status = "未开始"
    else:
        completed = all(item.get("status") == "Completed" 
                      for item in so.custom_production_items)
        status = "已完成" if completed else "生产中"
    
    so.db_set("custom_production_status", status)