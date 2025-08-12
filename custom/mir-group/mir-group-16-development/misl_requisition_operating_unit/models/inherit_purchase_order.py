from odoo import models, fields, api


class InheritPurchaseOrder(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.order'

    operating_unit_id = fields.Many2one('operating.unit', string="Operating Unit")

    @api.onchange('custom_requisition_id')
    def onchange_custom_requisition_id(self):
        super(InheritPurchaseOrder, self).onchange_custom_requisition_id()
        if self.custom_requisition_id:
            self.operating_unit_id = self.custom_requisition_id.requester_operating_unit.id
            self.picking_type_id = self.custom_requisition_id.warehouse_id.in_type_id.id

    @api.onchange('requisition_id')
    def _onchange_requisition_id(self):
        super(InheritPurchaseOrder, self)._onchange_requisition_id()
        if self.requisition_id:
            self.operating_unit_id = self.requisition_id.custom_requisition_id.requester_operating_unit.id
