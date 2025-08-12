from odoo import api, fields, models, _


class StockLocation(models.Model):
    _inherit = "stock.location"

    is_loan_location = fields.Boolean(string="Is a Loan Location", default=False)
