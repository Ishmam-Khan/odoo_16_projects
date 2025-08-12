# -*- coding: utf-8 -*-

from odoo import fields, models, api


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    product_cat_wise_ref = fields.Boolean(
        "Product Category Wise Reference", default=True, config_parameter="mir_stock.product_cat_wise_ref"
    )
    product_ref_separator = fields.Char(
        "Product Internal Reference Separator",
        default="""/""",
        config_parameter="mir_stock.product_ref_separator"
    )
    product_ref_padding = fields.Integer(
        "Product Internal Reference Padding",
        default=4,
        config_parameter="mir_stock.product_ref_padding"
    )

    @api.onchange("product_cat_wise_ref", "product_ref_padding", "product_ref_separator")
    def _compute_complete_prefix(self):
        categories = self.env["product.category"].sudo().search([])
        for category in categories:
            category._compute_complete_prefix()
