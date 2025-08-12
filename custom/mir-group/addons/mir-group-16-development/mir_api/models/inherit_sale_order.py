from odoo import fields, models, api


class SaleOrder(models.Model):
    _inherit = "sale.order"

    responsible_person = fields.Many2one('res.partner', string='Responsible Person')
