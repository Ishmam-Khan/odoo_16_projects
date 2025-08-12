from odoo import fields, models


class ResPartner(models.Model):
    _inherit = 'res.partner'

    is_driver = fields.Boolean(string='Is Driver', invisible=True, default=False)
