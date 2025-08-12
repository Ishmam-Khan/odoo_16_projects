from odoo import api, fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    tax_card = fields.Char(string='Tax Card No')
    company_stamp = fields.Binary(string='Company Stamp', copy=False)
