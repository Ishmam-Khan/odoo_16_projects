# -*- coding: utf-8 -*-

from odoo import api, fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    default_code = fields.Char(compute="_compute_default_code", store=True)

    @api.onchange("categ_id")
    def _compute_default_code(self):
        for product in self:
            if product.categ_id != product._origin.categ_id or not product.default_code:
                product.default_code = product.categ_id.next_sequence or ""
            else:
                product.default_code = product._origin.default_code

    def write(self, vals):
        categ_id = vals.get("categ_id", False) or self.categ_id.id

        if self.categ_id.id != categ_id or not any(self.mapped("default_code")):
            Category = self.env["product.category"].browse(categ_id)
            vals["default_code"] = Category.next_sequence
            sequence_category = Category.get_sequence_category()
            sequence_category.next_number = sequence_category.next_number + 1

        return super().write(vals)

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            categ_id = vals.get("categ_id", False) or self.categ_id.id
            Category = self.env["product.category"].browse(categ_id)
            vals["default_code"] = Category.next_sequence
            sequence_category = Category.get_sequence_category()
            sequence_category.next_number = sequence_category.next_number + 1

        return super().create(vals_list)


class ProductProduct(models.Model):
    _inherit = "product.product"

    default_code = fields.Char(
        compute="_compute_default_code", store=True, tracking=True
    )

    @api.onchange("categ_id")
    def _compute_default_code(self):
        for product in self:
            if product.categ_id != product._origin.categ_id or not product.default_code:
                product.default_code = product.categ_id.next_sequence or ""
            else:
                product.default_code = product._origin.default_code

    def write(self, vals):
        categ_id = vals.get("categ_id", False) or self.categ_id.id

        res = super().write(vals)
        categ_id = vals.get("categ_id", False) or self.categ_id.id

        for rec in self:
            if rec.categ_id.id != categ_id or not rec.default_code:
                Category = self.env["product.category"].browse(categ_id)
                rec.default_code = Category.next_sequence
                sequence_category = Category.get_sequence_category()
                sequence_category.next_number = sequence_category.next_number + 1

        return res
