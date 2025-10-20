# my_override/report/bom_demand_simulator_report/bom_demand_simulator_report.py
import frappe
from my_override.overrides.stock_utils import get_stock_for_items

def execute(filters=None):
    columns = [
        {"label": "BOM单", "fieldname": "bom", "fieldtype": "Link", "options": "BOM", "width": 200},
        {"label": "产品名称", "fieldname": "item_name", "fieldtype": "Data", "width": 150},
        {"label": "可生产数", "fieldname": "produceable_qty", "fieldtype": "Int", "width": 100},
        {"label": "需求数量", "fieldname": "demand_qty", "fieldtype": "Int", "width": 100},
        {"label": "固定需求", "fieldname": "default_demand_qty", "fieldtype": "Int", "width": 100}, 
        {"label": "缺料详情", "fieldname": "shortage", "fieldtype": "Data", "width": 600},
    ]

    bom_list = frappe.get_all("BOM", filters={"docstatus": 1}, fields=["name", "item_name", "default_demand_qty"])
    
    # 批量获取所有物料
    all_items = set()
    bom_items_map = {}
    for bom in bom_list:
        bom_doc = frappe.get_doc("BOM", bom["name"])
        bom_items_map[bom["name"]] = bom_doc.items
        for item in bom_doc.items:
            all_items.add(item.item_code)
    
    # 批量查询库存
    stock_map = get_stock_for_items(all_items)
    
    data = []
    for bom in bom_list:
        max_qty = float('inf')
        bom_items = bom_items_map.get(bom["name"], [])
        
        for item in bom_items:
            stock = stock_map.get(item.item_code, 0)
            required = float(item.qty or 1)
            if required > 0:
                max_qty = min(max_qty, stock // required)

        data.append({
            "bom": bom["name"],
            "item_name": bom["item_name"],
            "produceable_qty": max_qty if max_qty != float('inf') else 0,
            "demand_qty": 0,
            "default_demand_qty": bom.get("default_demand_qty", 0),
            "shortage": "无"
        })

    return columns, data


