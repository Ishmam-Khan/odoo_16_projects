from odoo import models, fields, api


class MrpProduction(models.Model):
    _inherit = 'mrp.production'

    requisition_id = fields.Many2one('requisition.master', string='Requisition No.')
    requisition_line_id = fields.Many2one('requisition.product.service', string='Requisition Line Id')

    @api.onchange('requisition_id')
    def onchange_requisition_id(self):
        if self.requisition_id:
            self.location_src_id = self.requisition_id.warehouse_id.lot_stock_id.id
            self.location_dest_id = self.requisition_id.warehouse_id.lot_stock_id.id
            self.picking_type_id = self.requisition_id.warehouse_id.manu_type_id.id
            if len(self.requisition_id.prod_serv_requisition_id) == 1:
                self.product_id = self.requisition_id.prod_serv_requisition_id[0].product_id

    @api.onchange('requisition_id')
    def _onchange_requisition_product_id(self):
        if self.requisition_id:
            return {'domain': {'product_id': [('id', 'in',
                                               self.requisition_id.prod_serv_requisition_id.mapped('product_id').ids)]}}

    @api.onchange('product_id', 'picking_type_id', 'company_id')
    def _onchange_product_id(self):
        """ Finds UoM of changed product. """
        if not self.product_id:
            self.bom_id = False
        elif not self.bom_id or self.bom_id.product_tmpl_id != self.product_tmpl_id or (
                self.bom_id.product_id and self.bom_id.product_id != self.product_id):
            bom = self.env['mrp.bom']._bom_find(self.product_id, picking_type=self.picking_type_id,
                                                company_id=self.company_id.id, bom_type='normal')[self.product_id]
            if bom:
                self.bom_id = bom.id
                if self.env.context.get('product_qty'):
                    self.product_qty = self.env.context.get('product_qty')
                else:
                    self.product_qty = self.bom_id.product_qty
                self.product_uom_id = self.bom_id.product_uom_id.id
            else:
                self.bom_id = False
                self.product_uom_id = self.product_id.uom_id.id
                if self.env.context.get('product_qty'):
                    self.product_qty = self.env.context.get('product_qty')

    @api.onchange('bom_id')
    def _onchange_bom_id(self):
        if not self.product_id and self.bom_id:
            self.product_id = self.bom_id.product_id or self.bom_id.product_tmpl_id.product_variant_ids[:1]
        if self.env.context.get('product_qty'):
            self.product_qty = self.env.context.get('product_qty')
        else:
            self.product_qty = self.bom_id.product_qty
        self.product_uom_id = self.bom_id and self.bom_id.product_uom_id.id or self.product_id.uom_id.id
        self.move_raw_ids = [(2, move.id) for move in self.move_raw_ids.filtered(lambda m: m.bom_line_id)]
        self.move_finished_ids = [(2, move.id) for move in self.move_finished_ids]
        self.picking_type_id = self.bom_id.picking_type_id or self.picking_type_id