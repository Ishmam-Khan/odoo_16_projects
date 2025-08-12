from odoo import _, api, fields, models


class AccountPayment(models.Model):
    _inherit = "account.payment"

    responsible_person = fields.Many2one('res.partner', string='Responsible Person')
