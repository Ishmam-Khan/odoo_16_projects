from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    default_code = fields.Char('Internal Reference', store=True, readonly=True)

    _sql_constraints = [('default_code_uniq', 'unique (default_code)', "Internal reference name already exists !")]

    @api.model
    def create(self, vals):
        if 'default_code' not in vals or not vals['default_code']:
            vals['default_code'] = self.env['ir.sequence'].next_by_code('product.default.code') or '/'
        return super(ProductTemplate, self).create(vals)
