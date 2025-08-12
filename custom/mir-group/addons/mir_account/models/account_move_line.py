from odoo import api, fields, models


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    def get_product_description(self):
        stock_moves = self.move_id.stock_picking_ids.mapped('move_ids_without_package')
        product_lines = stock_moves.filtered(lambda sm: sm.product_id == self.product_id)

        product_description = product_lines[0].description_picking if product_lines else ''

        return product_description



