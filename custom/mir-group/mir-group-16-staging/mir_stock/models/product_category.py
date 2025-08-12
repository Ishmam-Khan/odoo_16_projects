# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ProductCategory(models.Model):
    _inherit = "product.category"

    def _default_prefix(self):
        return self.name[:2].upper() if self.name else ""

    prefix = fields.Char("Prefix", copy=False, default=_default_prefix)
    complete_prefix = fields.Char(
        "Complete Prefix",
        compute="_compute_complete_prefix",
        store=True,
        recursive=True,
        copy=False,
    )
    next_number = fields.Integer("Next Number", default=1, required=True, copy=False)
    next_sequence = fields.Char("Next Sequence", compute="_compute_last_seq")
    is_fuel = fields.Boolean(string="Is Fuel/Lubricant Category?")

    @api.depends("prefix", "parent_id.complete_prefix")
    def _compute_complete_prefix(self):
        separator = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("mir_stock.product_ref_separator", """/""")
        )

        for category in self:
            parent = category.parent_id

            if parent:
                separator = (
                    (separator or "-")

                    if parent.complete_prefix and category.prefix
                    else ""
                )
                category.complete_prefix = f"""{parent.complete_prefix or ''}{separator}{category.prefix or ''}"""
            else:
                category.complete_prefix = category.prefix or ""

    def get_sequence_category(self):
        self.ensure_one()

        return (
            self

            if self.prefix
            else self.parent_id.get_sequence_category()

            if self.parent_id
            else self
        )

    @api.depends(
        "prefix", "complete_prefix", "parent_id.complete_prefix", "next_number"
    )
    def _compute_last_seq(self):
        padding = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("mir_stock.product_ref_padding", 4)
        )

        for category in self:
            sequence_category = category.get_sequence_category()
            category.next_sequence = f"{category.complete_prefix or ''}{sequence_category.next_number:0{padding}d}"
