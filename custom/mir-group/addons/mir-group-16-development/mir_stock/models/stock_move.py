from odoo import models, fields, api, _
from odoo.exceptions import UserError


class StockMove(models.Model):
    _inherit = "stock.move"

    def write(self, vals):
        res = super(StockMove, self).write(vals)
        if 'quantity_done' in vals and any(picking.state == 'done' for picking in self.picking_id):
            raise UserError(_('You cannot change the quantity of a stock move that has already been done.'))
        return res


class StockMoveLine(models.Model):
    _inherit = "stock.move.line"

    def write(self, vals):
        res = super(StockMoveLine, self).write(vals)
        if 'qty_done' in vals and any(picking.state == 'done' for picking in self.move_id.picking_id):
            raise UserError(_('You cannot change the quantity of a stock move that has already been done.'))
        return res
