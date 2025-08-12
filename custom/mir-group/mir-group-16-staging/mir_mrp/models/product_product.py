# -*- coding: utf-8 -*-

from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    auto_mo_bom_id = fields.Many2one(comodel_name="mrp.bom", string="Auto Manufacturing BOM", domain="[('product_tmpl_id', '=', id)]", tracking=True)


class ProductProduct(models.Model):
    _inherit = "product.product"

    auto_mo_bom_id = fields.Many2one(comodel_name="mrp.bom", string="Auto Manufacturing BOM", domain="['|', ('product_id', '=', id), ('product_tmpl_id', '=', product_tmpl_id)]", tracking=True)
