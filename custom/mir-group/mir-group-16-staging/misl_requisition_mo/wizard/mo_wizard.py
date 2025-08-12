from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class MoWizard(models.TransientModel):
    _name = 'mo.wizard'

    def _get_default_location_dest_id(self):
        requisition_id = self.env.context.get('requisition_id')
        requisition_obj = self.env['requisition.master'].browse(requisition_id)
        return requisition_obj.requester_operating_unit.warehouse_id.lot_stock_id.id

    product_id = fields.Many2one('product.product', string='Product')
    qty = fields.Float(string='Quantity', default=1)
    requisition_id = fields.Many2one('requisition.master', string='Requisition No.', default=lambda self: self.env.context.get('requisition_id'))
    location_dest_id = fields.Many2one('stock.location', string='Destination Location', default=_get_default_location_dest_id)
    requisition_line_id = fields.Many2one('requisition.product.service', string='Requisition Line Id')

    @api.onchange('requisition_id')
    def onchange_requisition_id(self):
        if self.requisition_id:
            product_ids = [product_line.product_id.id for product_line in self.requisition_id.prod_serv_requisition_id]
            domain = [('id', 'in', product_ids)]
            res = {'domain': {'product_id': domain}}
            return res
        return {'domain': {'product_id': [('id', 'in', [])]}}

    @api.onchange('product_id', 'requisition_id')
    def onchange_product_id(self):
        if self.product_id and self.requisition_id:
            req_line_id = self.env['requisition.product.service'].search([('product_id', '=', self.product_id.id), ('requisition_id', '=', self.requisition_id.id)])
            self.requisition_line_id = req_line_id[0].id if req_line_id else False

    @api.constrains('qty', 'requisition_line_id')
    def _check_qty(self):
        if self.qty > self.requisition_line_id.remaining_qty:
            raise ValidationError(_('Quantity Exceeded!!!'))
