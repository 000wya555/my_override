frappe.listview_settings['Sales Order Simple Info'] = {
    add_fields: ['sales_order', 'name_1', 'contact_method_1', 'amount_1', 'equipment_number_1'],
    
    onload: function(listview) {
        listview.page.add_menu_item(__('按销售订单筛选'), function() {
            frappe.prompt({
                fieldname: 'sales_order',
                label: __('销售订单'),
                fieldtype: 'Link',
                options: 'Sales Order'
            }, function(values) {
                listview.filter_area.add({
                    fieldname: 'sales_order',
                    operator: '=',
                    value: values.sales_order
                });
            });
        });
    }
};