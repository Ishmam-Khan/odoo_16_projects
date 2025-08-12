from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    dot_challan_print = fields.Boolean(
        related='company_id.dot_challan_print',
        string='Dot Challan Print', readonly=False)
    dot_challan_template_id = fields.Many2one(
        related='company_id.dot_challan_template_id', readonly=False)


class ResCompany(models.Model):
    _inherit = 'res.company'

    dot_challan_print = fields.Boolean(
        string='Dot Challan Print', default=False)
    dot_challan_template_id = fields.Many2one('ir.actions.report', string='Dot Challan Report',
                                              domain="[('binding_type', '=', 'report'), ('model', '=', 'stock.picking')]")
