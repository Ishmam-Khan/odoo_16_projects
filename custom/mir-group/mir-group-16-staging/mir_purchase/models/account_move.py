from odoo import models, fields, api, _


class AccountMove(models.Model):
    _inherit = 'account.move'

    is_po_return_adjustment = fields.Boolean(string='Is Adjustment Journal', default=False)
    picking_id = fields.Many2one(
        'stock.picking', related='stock_move_id.picking_id',
        string="", readonly=True)