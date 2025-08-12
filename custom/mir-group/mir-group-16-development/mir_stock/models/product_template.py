from odoo import fields, api, models


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    company_id = fields.Many2one(
        'res.company', 'Company', index=True, default=lambda self: self.env.company,)

    @api.onchange('detailed_type')
    def onchange_product_type(self):
        for rec in self:
            if rec.detailed_type == 'service':
                rec.invoice_policy = 'order'
            elif rec.detailed_type == 'product':
                rec.invoice_policy = 'delivery'
