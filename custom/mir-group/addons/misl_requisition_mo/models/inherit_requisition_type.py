from odoo import models, fields, api


class ProductServiceRequisition(models.Model):
    _inherit = 'requisition.product.service'

    requisition_type = fields.Selection(selection_add=[
        ('manufacture', "Manufacturing")])
    mrp_ids = fields.One2many('mrp.production', 'requisition_line_id', string='Mrp IDS')

    # this function is rewritten from misl_requisition_consumption/models/inherit_requisition_types.py
    @api.depends('move_ids.state', 'move_ids.scrapped', 'move_ids.product_uom_qty', 'move_ids.product_uom',
                 'purchase_line_ids.qty_received', 'requisition_line_ids.received_qty', 'mrp_ids.product_qty')
    def _compute_qty_delivered(self):
        for line in self:
            # TODO: maybe one day, this should be done in SQL for performance sake
            # if line.requisition_type == 'budget':
            #     line.received_qty = sum(l.received_qty for l in line.budget_requisition_line_ids)
            if line.requisition_type == 'use':
                line.received_qty = sum(l.received_qty for l in
                                        line.requisition_line_ids.filtered(lambda x: x.requisition_type != 'consume'))
            elif line.requisition_type == 'inventory':
                qty = 0.0
                outgoing_moves, incoming_moves = line._get_outgoing_incoming_moves()
                for move in outgoing_moves:
                    if move.state != 'done':
                        continue
                    qty -= move.product_uom._compute_quantity(move.product_uom_qty, line.product_uom_id,
                                                              rounding_method='HALF-UP')
                for move in incoming_moves:
                    if move.state != 'done':
                        continue
                    qty += move.product_uom._compute_quantity(move.product_uom_qty, line.product_uom_id,
                                                              rounding_method='HALF-UP')
                line.received_qty = qty
            elif line.requisition_type == 'purchase':
                line.received_qty = sum(purchase_line.qty_received for purchase_line in line.purchase_line_ids)
            elif line.requisition_type == 'manufacture':
                line.received_qty = sum(mrp.product_qty for mrp in line.mrp_ids if mrp.state == 'done')
            elif line.requisition_type == 'consume':
                qty = 0.0
                outgoing_moves, incoming_moves = line._get_consumption_outgoing_incoming_moves()
                for move in outgoing_moves:
                    if move.state != 'done':
                        continue
                    qty += move.product_uom._compute_quantity(move.product_uom_qty, line.product_uom_id,
                                                              rounding_method='HALF-UP')
                for move in incoming_moves:
                    if move.state != 'done':
                        continue
                    qty -= move.product_uom._compute_quantity(move.product_uom_qty, line.product_uom_id,
                                                              rounding_method='HALF-UP')
                line.received_qty = qty
            else:
                line.received_qty = 0.0


# class ManpowerRequisition(models.Model):
#     _inherit = 'requisition.manpower'
#
#     requisition_type = fields.Selection(selection_add=[
#         ('manufacture', "Manufacturing"),
#     ])
#
#
# class MoneyRequisition(models.Model):
#     _inherit = 'requisition.money'
#
#     requisition_type = fields.Selection(selection_add=[
#         ('manufacture', "Manufacturing"),
#     ])


