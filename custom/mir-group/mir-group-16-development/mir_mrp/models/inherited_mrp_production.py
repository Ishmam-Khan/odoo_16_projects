from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class InheritedMrpProduction(models.Model):
    _inherit = 'mrp.production'

    note = fields.Text(string='Note')

    # def action_confirm(self):
    #     for production in self:
    #         not_available = production.move_raw_ids.filtered(lambda line: not self.check_available_qty(line.location_id, line.product_id, line.product_uom_qty))
    #
    #         if not_available:
    #             raise ValidationError(_(f"{', '.join(not_available.mapped('product_id.display_name'))} not available in stock"))
    #
    #     res = super(InheritedMrpProduction, self).action_confirm()
    #
    #     return res
    #
    # def button_mark_done(self):
    #     for production in self:
    #         not_available = production.move_raw_ids.filtered(
    #             lambda line: not self.check_available_qty(line.location_id, line.product_id, line.quantity_done or line.product_uom_qty))
    #
    #         if not_available:
    #             raise ValidationError(
    #                 _(f"{', '.join(not_available.mapped('product_id.display_name'))} not available in stock"))
    #
    #     res = super().button_mark_done()
    #
    #     return res
    #
    #
    # def check_available_qty(self, location_id, product_id, qty):
    #     quant = self.env['stock.quant'].search([
    #         ('location_id', '=', location_id.id),
    #         ('product_id', '=', product_id.id)
    #     ])
    #
    #     return qty <= quant.quantity