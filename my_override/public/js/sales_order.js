frappe.ui.form.on("Sales Order", {
    refresh: function(frm) {
        update_payment_status(frm);
    },
    
    customer: function(frm) {
        if (frm.is_new() && frm.doc.customer) {
            load_customer_info(frm);
        }
    },
    
    onload: function(frm) {
        calculate_payment_total(frm);
    },
    
    paid_1: function(frm) {
        update_payment_status(frm);
        check_payment_exceed(frm);
    },
    
    grand_total: function(frm) {
        update_payment_status(frm);
        check_payment_exceed(frm);
    },
    
    before_save: function(frm) {
        calculate_payment_total(frm);
        if (check_payment_exceed(frm)) {
            frappe.validated = false;
        }
    },
    
    setup: function(frm) {
        frm.add_custom_button(__('更新付款状态'), function() {
            calculate_payment_total(frm);
        }).addClass('btn-default');
        
        if (!frm.is_new()) {
            frm.add_custom_button(__('查看独立表数据'), function() {
                frappe.set_route('List', 'Sales Order Simple Info', {
                    sales_order: frm.doc.name
                });
            }).addClass('btn-default');
        }
    },
    
    after_grid_row_add: function(frm, cdt, cdn) {
        if (cdt === "Sales Order Payment Details") {
            // 自动点击表格的更新按钮，将修改保存到主文档
            setTimeout(() => {
                const grid = frm.fields_dict.custom_payment_details.grid;
                if (grid && grid.grid_buttons && grid.grid_buttons.update_df) {
                    grid.grid_buttons.update_df.onclick();
                }
                calculate_payment_total(frm);
            }, 100);
        }
    }
});

frappe.ui.form.on("Sales Order Payment Details", {
    payment_amount: function(frm, cdt, cdn) {
        // 金额修改后自动更新
        setTimeout(() => {
            const grid = frm.fields_dict.custom_payment_details.grid;
            if (grid && grid.grid_buttons && grid.grid_buttons.update_df) {
                grid.grid_buttons.update_df.onclick();
            }
            calculate_payment_total(frm);
        }, 100);
    },
    
    form_render: function(frm, cdt, cdn) {
        // 行渲染后自动更新
        setTimeout(() => {
            calculate_payment_total(frm);
        }, 100);
    },
    
    payment_details_remove: function(frm, cdt, cdn) {
        // 删除行后自动更新
        setTimeout(() => {
            const grid = frm.fields_dict.custom_payment_details.grid;
            if (grid && grid.grid_buttons && grid.grid_buttons.update_df) {
                grid.grid_buttons.update_df.onclick();
            }
            calculate_payment_total(frm);
        }, 100);
    }
});

function calculate_payment_total(frm) {
    if (!frm.fields_dict.paid_1) return;
    
    let total = 0;
    if (frm.doc.custom_payment_details) {
        frm.doc.custom_payment_details.forEach(payment => {
            if (payment.payment_amount) {
                total += flt(payment.payment_amount);
            }
        });
    }
    
    frm.set_value('paid_1', total);
    update_payment_status(frm);
    check_payment_exceed(frm);
}

function update_payment_status(frm) {
    if (!frm.doc.grand_total || !frm.doc.paid_1) {
        frm.set_value('payment_status_1', '未付款');
        return;
    }
    
    const grandTotal = flt(frm.doc.grand_total);
    const paidAmount = flt(frm.doc.paid_1);
    
    if (paidAmount <= 0) {
        frm.set_value('payment_status_1', '未付款');
    } else if (paidAmount < grandTotal) {
        frm.set_value('payment_status_1', '部分付款');
    } else {
        frm.set_value('payment_status_1', '已付款');
    }
}

function check_payment_exceed(frm) {
    if (frm.doc.grand_total && frm.doc.paid_1) {
        const grandTotal = flt(frm.doc.grand_total);
        const paidAmount = flt(frm.doc.paid_1);
        
        if (paidAmount > grandTotal) {
            frappe.msgprint({
                title: __('警告'),
                indicator: 'red',
                message: __('付款总额超过订单总金额！当前总金额: {0}, 付款总额: {1}', 
                    [format_currency(grandTotal), format_currency(paidAmount)])
            });
            return true;
        }
    }
    return false;
}

function load_customer_info(frm) {
    if (!frm.doc.customer) return;
    
    frappe.call({
        method: "frappe.client.get",
        args: { doctype: "Customer", name: frm.doc.customer },
        callback: function(r) {
            if (r.message) {
                const customer = r.message;
                frm.set_value("custom_customer_address", customer.custom_名称 || "");
                frm.set_value("custom_customer_contact", customer.custom_联系方式 || "");
            }
        }
    });
}

function format_currency(amount) {
    return frappe.format(amount, {
        fieldtype: "Currency",
        options: frappe.defaults.get_default("currency")
    });
}


/* ===== 仅导入 item_code + planned_qty（uom 自动带） ===== */
frappe.ui.form.on('Sales Order', {
    refresh(frm) {
        if (frm.__pd_min_btn) return;
        frm.__pd_min_btn = 1;

        if (!frm.is_new()) {
            frm.add_custom_button(__('创建生产发货'), () => {
                let items = (frm.doc.items || []).map(d => ({
                    item_code   : d.item_code,
                    planned_qty : d.qty,
                    uom         : d.uom   // 从原单据带
                }));

                let d = new frappe.ui.Dialog({
                    title: __('编辑 Items - 生产发货'),
                    fields: [{
                        fieldtype: 'Table',
                        fieldname: 'production_table',
                        label: '生产表',
                        cannot_add_rows: false,
                        in_place_edit: true,
                        data: items,
                        fields: [
                            {fieldtype: 'Link', fieldname: 'item_code',   options: 'Item', label: '物料',      reqd: 1, in_list_view: 1},
                            {fieldtype: 'Int',  fieldname: 'planned_qty', label: '计划数量', reqd: 1, in_list_view: 1, non_negative: 1},
                            {fieldtype: 'Link', fieldname: 'uom',         options: 'UOM',  label: '单位',  reqd: 0, in_list_view: 0, read_only: 1} // 只读且隐藏
                        ]
                    }],
                    primary_action_label: '保存并创建发货单',
                    primary_action() {
                        const rows = d.get_values().production_table;
                        frappe.call({
                            method: 'my_override.overrides.sales_order.create_pd_min',
                            args: {
                                sales_order      : frm.doc.name,
                                production_table : rows
                            },
                            callback(r) {
                                d.hide();
                                frappe.set_route('Form', 'Production invoices', r.message);
                            }
                        });
                    }
                });
                d.show();
            }, __('操作'));
        }
    }
});