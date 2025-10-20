# my_override/overrides/stock_utils.py
import frappe
import math
from collections import defaultdict

def get_stock_for_items(item_codes, warehouse="产品仓 - W"):
    """批量查询多个物料的库存"""
    if not item_codes:
        return {}
    bins = frappe.db.get_all("Bin", 
        filters={"warehouse": warehouse, "item_code": ["in", item_codes]},
        fields=["item_code", "actual_qty"]
    )
    return {bin.item_code: (bin.actual_qty or 0) for bin in bins}

def get_suppliers_for_items(item_codes):
    """获取物料的主供应商(直接从物料主数据的supplier字段获取)"""
    if not item_codes:
        return {}
    
    # 直接从Item表中获取supplier字段
    items = frappe.db.get_all("Item",
        filters={"name": ["in", item_codes]},
        fields=["name as item_code", "supplier"]
    )
    
    # 转换为{item_code: supplier}的字典
    return {item.item_code: item.supplier for item in items if item.supplier}

@frappe.whitelist()
def calculate_shortage(rows):
    """按【需求数量 + 固定需求 - 可生产数】计算缺料详情"""
    rows = frappe.parse_json(rows)
    results = []

    # 1. 汇总真实需求 = 需求数量 + 固定需求
    item_demand = defaultdict(int)
    bom_items   = {}

    for row in rows:
        bom = row.get("bom")
        # 关键：真实需求 = 需求数量 + 固定需求
        real_qty = int(row.get("demand_qty", 0)) + int(row.get("default_demand_qty", 0))
        if real_qty <= 0:
            continue

        try:
            bom_doc = frappe.get_doc("BOM", bom)
            bom_items[bom] = bom_doc.items
            for item in bom_doc.items:
                item_demand[item.item_code] += math.ceil(float(item.qty or 0) * real_qty)
        except frappe.DoesNotExistError:
            frappe.log_error(f"BOM {bom} not found")
            bom_items[bom] = []

    # 2. 库存 & 供应商
    item_codes = list(item_demand.keys())
    stock_map   = get_stock_for_items(item_codes)
    supplier_map = get_suppliers_for_items(item_codes)

    global_shortage = {}
    for item_code, needed in item_demand.items():
        stock = stock_map.get(item_code, 0)
        if stock < needed:
            global_shortage[item_code] = {
                'shortage_qty': needed - stock,
                'supplier': supplier_map.get(item_code, '未设置')
            }

    # 3. 回写每行缺料字符串
    for row in rows:
        bom = row.get("bom")
        real_qty = int(row.get("demand_qty", 0)) + int(row.get("default_demand_qty", 0))
        bom_shortage = {}
        for item in bom_items.get(bom, []):
            item_code = item.item_code
            if item_code in global_shortage:
                item_needed = math.ceil(float(item.qty or 0) * real_qty)
                total_needed = item_demand[item_code]
                bom_shortage[item_code] = round(
                    global_shortage[item_code]['shortage_qty'] * (item_needed / total_needed))

        shortage_str = ", ".join([f"{k}:缺{v}" for k, v in bom_shortage.items()]) if bom_shortage else "无"
        results.append({
            "bom": bom,
            "shortage": shortage_str
        })

    return {
        'bom_shortages': results,
        'global_shortage': global_shortage
    }