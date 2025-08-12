from odoo import models, fields, api, _
import datetime
from odoo.exceptions import ValidationError


class InheritPurchaseRequisition(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.requisition'

    operating_unit_id = fields.Many2one('operating.unit', string="Operating Unit")

    @api.onchange('custom_requisition_id')
    def onchange_custom_requisition_id(self):
        super(InheritPurchaseRequisition, self).onchange_custom_requisition_id()
        if self.custom_requisition_id:
            self.warehouse_id = self.custom_requisition_id.requester_operating_unit.warehouse_id.id
            self.picking_type_id = self.custom_requisition_id.requester_operating_unit.warehouse_id.in_type_id.id
            self.operating_unit_id = self.custom_requisition_id.requester_operating_unit.id

        else:
            self.operating_unit_id = False
