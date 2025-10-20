/* ================== BOM Demand Simulator Report 前端 ================== */
frappe.query_reports["BOM Demand Simulator Report"] = {
    onload: function(report) {
        /* -------- 计算缺料详情按钮 -------- */
        report.page.add_inner_button("计算缺料详情", function() {
            const rows = report.data.filter(row => row.default_demand_qty > 0);
            if (!rows.length) {
                frappe.msgprint("请至少维护一个固定需求数量");
                return;
            }
            frappe.call({
                method: "my_override.overrides.stock_utils.calculate_shortage",
                args: { rows: JSON.stringify(rows) },
                callback: function(r) {
                    if (r.message) {
                        r.message.bom_shortages.forEach(result => {
                            const row = report.data.find(r => r.bom === result.bom);
                            if (row) row.shortage = result.shortage;
                        });
                        report.datatable.refresh();
                    }
                }
            });
        });

        /* -------- 统计所有缺料按钮（带导出） -------- */
        report.page.add_inner_button("统计所有缺料", function() {
            const rows = report.data.filter(row => row.default_demand_qty > 0);
            if (!rows.length) {
                frappe.msgprint("请至少维护一个固定需求数量");
                return;
            }
            frappe.call({
                method: "my_override.overrides.stock_utils.calculate_shortage",
                args: { rows: JSON.stringify(rows) },
                callback: function(r) {
                    if (r.message) {
                        const global_shortage = r.message.global_shortage || {};
                        const table_data = Object.keys(global_shortage).map(item_code => {
                            const data = global_shortage[item_code];
                            return {
                                item_code: item_code,
                                shortage_qty: data.shortage_qty || 0,
                                supplier: data.supplier || "未设置"
                            };
                        });

                        const dialog = new frappe.ui.Dialog({
                            title: "缺料统计",
                            fields: [{
                                fieldtype: "HTML",
                                fieldname: "shortage_table",
                                options: `
                                    <div class="shortage-table-container" style="max-height: 60vh; overflow: auto;">
                                        <table class="table table-bordered">
                                            <thead><tr><th>物料编码</th><th>缺料数量</th><th>供应商</th></tr></thead>
                                            <tbody>
                                                ${table_data.map(item => `
                                                    <tr><td>${item.item_code}</td><td>${item.shortage_qty}</td><td>${item.supplier}</td></tr>
                                                `).join('')}
                                                ${table_data.length === 0 ? '<tr><td colspan="3" style="text-align: center;">无缺料</td></tr>' : ''}
                                            </tbody>
                                        </table>
                                    </div>
                                    <div class="text-center" style="margin-top: 15px;">
                                        <button class="btn btn-primary btn-lg" id="export_excel_btn">
                                            <i class="octicon octicon-file-text"></i> 导出Excel表格
                                        </button>
                                    </div>
                                `
                            }],
                            primary_action: null
                        });
                        dialog.show();

                        dialog.$wrapper.find("#export_excel_btn").on("click", function() {
                            if (frappe.utils && frappe.utils.export_csv) {
                                try {
                                    frappe.utils.export_csv(
                                        [{ label: "物料编码", fieldname: "item_code" },
                                         { label: "缺料数量", fieldname: "shortage_qty" },
                                         { label: "供应商", fieldname: "supplier" }],
                                        table_data,
                                        "缺料统计_" + frappe.datetime.get_today() + ".csv"
                                    );
                                    return;
                                } catch (e) {
                                    console.warn("标准导出失败:", e);
                                }
                            }
                            try {
                                let csvContent = "物料编码,缺料数量,供应商\n";
                                table_data.forEach(item => {
                                    csvContent += `"${item.item_code}","${item.shortage_qty}","${item.supplier}"\n`;
                                });
                                const blob = new Blob(["\uFEFF" + csvContent], { type: "text/csv;charset=utf-8;" });
                                const url = URL.createObjectURL(blob);
                                const link = document.createElement("a");
                                link.href = url;
                                link.download = `缺料统计_${frappe.datetime.get_today()}.csv`;
                                document.body.appendChild(link);
                                link.click();
                                setTimeout(() => {
                                    document.body.removeChild(link);
                                    URL.revokeObjectURL(url);
                                }, 100);
                                frappe.show_alert({ message: "Excel文件已生成，请查看下载内容", indicator: "green" }, 3);
                            } catch (e) {
                                console.error("导出失败:", e);
                                frappe.msgprint({ title: "导出失败", message: "无法生成Excel文件，请检查控制台错误", indicator: "red" });
                            }
                        });
                    }
                }
            });
        });
    },

    formatter: function(value, row, column, data, default_formatter) {
        if (column.fieldname === "demand_qty") {
            return `<input type="number" class="form-control input-xs" value="${data.demand_qty || 0}" 
                    oninput="frappe.query_reports['BOM Demand Simulator Report'].update_demand_qty(this, '${data.bom}')">`;
        }
        if (column.fieldname === "default_demand_qty") {
            return value || 0;   // ← 固定需求列直接显示数字
        }
        return default_formatter(value, row, column, data);
    },

    update_demand_qty: function(input, bom) {
        const qty = parseInt(input.value) || 0;
        const report = frappe.query_report;
        const row = report.data.find(r => r.bom === bom);
        if (row) row.demand_qty = qty;
        report.datatable.refresh();
    }
};

/* ---------- 样式兼容 ---------- */
$('<style>\
    #export_excel_btn { padding: 10px 30px; font-size: 14px; margin: 15px 0; }\
    .shortage-table-container table { width: 100%; border-collapse: collapse; }\
    .shortage-table-container th { background-color: #f5f7fa; padding: 10px; }\
</style>').appendTo('head');