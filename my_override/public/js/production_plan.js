frappe.ui.form.on("Production Plan", {
    refresh: function(frm) {
        // 这里不再添加"导入到发货单"按钮
        // 只保留原有的生产计划同步逻辑
        console.log("Production Plan refreshed");
    }
});