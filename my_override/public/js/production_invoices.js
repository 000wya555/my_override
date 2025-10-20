/* ========== Production invoices 自定义按钮 ========== */
frappe.ui.form.on('Production invoices', {
    refresh: function (frm) {
        /* 1. 写入销售订单 */
        if (frm.doc.sales_order) {
            frm.add_custom_button(
                __('写入销售订单'),
                () => {
                    frappe.confirm(
                        '确认把当前发货数据写入销售订单？',
                        () => {
                            frappe.call({
                                method: 'my_override.overrides.production_invoices.write_to_so_now',
                                args: { name: frm.doc.name },
                                callback: r => {
                                    frappe.msgprint(r.message);
                                    frappe.set_route('Form', 'Sales Order', frm.doc.sales_order);
                                }
                            });
                        },
                        __('写入')
                    );
                },
                __('操作')
            );
        }

        /* 2. 扣减库存：完全同等样式，无额外判断 */
        frm.add_custom_button(
            __('扣减库存'),
            () => {
                frappe.confirm(
                    '此操作将直接扣减「生产表」中物料的库存，确定继续？',
                    () => {
                        frappe.call({
                            method: 'my_override.overrides.production_invoices.deduct_stock',
                            args: { name: frm.doc.name },
                            callback: r => {
                                frappe.msgprint(r.message || '库存扣减完成');
                                frm.reload_doc();
                            }
                        });
                    },
                    __('扣减')
                );
            },
            __('操作')
        );
    }
});