from odoo import models, fields, api

class SaleOrder(models.Model):
    _inherit = 'sale.order'

    quotation_subject = fields.Char(string="Quotation Subject")
    custom_intro_html = fields.Html(string="Body", sanitize=True)
    quotation_template_id = fields.Many2one('sale.quotation.template', string="Quotation Template")

    @api.onchange('quotation_template_id')
    def _onchange_quotation_template_id(self):
        if self.quotation_template_id:
            self.quotation_subject = self.quotation_template_id.subject
            self.custom_intro_html = self.quotation_template_id.body
