from odoo import api, fields, models


class StockMove(models.Model):
    _inherit = 'stock.move'

    auto_mo_bom_id = fields.Many2one(comodel_name="mrp.bom", string="Auto Manufacturing BOM", tracking=True)



