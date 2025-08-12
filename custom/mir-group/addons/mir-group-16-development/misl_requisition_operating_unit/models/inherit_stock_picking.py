from odoo import models, fields, api


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    # @api.onchange('custom_requisition_id')
    # def onchange_requisition_id(self):
    #     super(StockPicking, self).onchange_requisition_id()
    #     requisition = self.custom_requisition_id
    #     if requisition:
    #         self.dest_operating_unit_id = requisition.requester_operating_unit.id

    # def get_stock_move_values(self, prod_line, requisition):
    #     result = super(StockPicking, self).get_stock_move_values(prod_line, requisition)
    #     result['location_id'] = requisition.requester_operating_unit.warehouse_id.int_type_id.default_location_src_id.id
    #     result['location_dest_id'] = requisition.requester_operating_unit.warehouse_id.int_type_id.default_location_dest_id.id