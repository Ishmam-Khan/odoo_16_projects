from odoo import models, fields, api


class RequisitionMain(models.Model):
    _inherit = 'requisition.master'

    source_type = fields.Selection(selection_add=[('sales', 'Sales Order')], string='Source Type')

    sale_order_id = fields.Many2one('sale.order', string='Sales Order')

    @api.onchange('sale_order_id')
    def onchange_sale_order_id(self):
        for rec in self:
            if rec.source_type == 'sales' and rec.item_type in ('product', 'service'):
                if rec.sale_order_id:
                    line_dict_list = []
                    for line in rec.sale_order_id.order_line:
                        line_dict_list.append(
                            {
                                'product_id': line.product_id,
                                'product_uom_id': line.product_uom,
                                'requisition_id': rec.id,
                                'product_qty': line.product_uom_qty - line.qty_delivered

                            }
                        )
                    rec.prod_serv_requisition_id = [(6, 0, [])]
                    rec.prod_serv_requisition_id = [(0, 0, dict_item) for dict_item in line_dict_list]
                else:
                    rec.prod_serv_requisition_id = [(6, 0, [])]
                    rec.sale_order_id = False
