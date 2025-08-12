from odoo import models, fields

class QuotationTemplate(models.Model):
    _name = 'sale.quotation.template'
    _description = 'Quotation Template'

    name = fields.Char(string="Template Name", required=True)
    subject = fields.Char(string="Subject")
    body = fields.Html(string="Body", sanitize=True)


