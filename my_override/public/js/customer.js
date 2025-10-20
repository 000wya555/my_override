frappe.ui.form.on("Customer", {
    refresh: function(frm) {
        // 已移除"添加所有未关联订单"按钮及其功能
        // 该功能已由销售订单提交时的自动关联功能替代
    }
});