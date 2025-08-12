# -*- coding: utf-8 -*-

from odoo import _, api, fields, models
from odoo.exceptions import ValidationError


SPLIT_METHOD = [
    ("equal", "Equal"),
    ("by_quantity", "By Quantity"),
    ("by_current_cost_price", "By Current Cost"),
    ("by_weight", "By Weight"),
    ("by_volume", "By Volume"),
]


class LandedCostTemplate(models.Model):
    _name = "landed.cost.template"
    _description = "Estimated Landed Cost Template"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(
        string="Landed Cost Template",
        index="trigram",
        copy=False,
        readonly=True,
        required=True,
        default=lambda s: _("New"),
    )

    product_id = fields.Many2one(
        "product.product",
        string="Product",
        copy=True,
        index=True,
        tracking=True,
        required=True,
        domain="[('landed_cost_ok', '=', False), '|', ('company_id', '=?', company_id), ('company_id', '=', False)]",
    )
    user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        check_company=True,
        copy=False,
        tracking=True,
        required=True,
    )
    template_date = fields.Date(
        string="Template Date",
        tracking=True,
        default=fields.Date.today,
        copy=False,
        required=True,
    )
    cost_lines = fields.One2many(
        "landed.cost.template.lines",
        "template_id",
        string="Cost Lines",
        copy=True,
        tracking=True,
        required=True,
    )
    internal_notes = fields.Html("Internal Notes")
    company_id = fields.Many2one(
        "res.company",
        "Company",
        index=True,
        default=lambda self: self.env.company,
    )

    _sql_constraints = [
        (
            "name",
            "unique (name)",
            "The name of the Landed Cost Template must be unique!",
        ),
        (
            "product_company_uniq",
            "unique(product_id, company_id)",
            "The product must be unique per company!",
        ),
    ]

    @api.constrains("cost_lines", "product_id", "company_id")
    def _check_cost_lines(self):
        """Cost Lines required"""
        without_cost_lines = self.filtered(lambda lc: not lc.cost_lines)
        if without_cost_lines:
            raise ValidationError(_(f"No cost lines found!\n Invalid Landed Cost Templates: {without_cost_lines.mapped('name')}"))

    @api.onchange("company_id")
    def _onchange_company(self):
        self.cost_lines = False
        self.product_id = False

    @api.returns("self", lambda value: value.id)
    def copy(self, default=None):
        default = dict(default or {})
        copied_lc = super().copy(default)
        copied_lc._message_log(
            body=_("This entry has been duplicated from %s", self._get_html_link())
        )

        return copied_lc

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            vals["name"] = self.env["ir.sequence"].next_by_code(
                "landed_cost_template_name"
            ) or _("New")

        return super().create(vals_list)

    def name_get(self):
        """Get default name"""
        res = [
            (rec.id, f"[{rec.name}] Estimated {rec.product_id.name} Landed Cost")

            for rec in self
        ]

        return res


class LandedCostTemplateLine(models.Model):
    _name = "landed.cost.template.lines"
    _description = "Landed Cost Template Line"
    _rec_name = "product_id"

    template_id = fields.Many2one(
        "landed.cost.template",
        string="Landed Cost Template",
        required=True,
        index=True,
        ondelete="cascade",
        check_company=True,
    )
    product_id = fields.Many2one(
        "product.product",
        "Product",
        required=True,
        check_company=True,
        domain="[('landed_cost_ok', '=', True), '|', ('company_id', '=?', company_id), ('company_id', '=', False)]",
    )
    account_id = fields.Many2one(
        "account.account",
        "Account",
        domain="[('deprecated', '=', False)]",
        required=True,
    )
    split_method = fields.Selection(
        SPLIT_METHOD,
        string="Split Method",
        required=True,
        help="Equal : Cost will be equally divided.\n"
        "By Quantity : Cost will be divided according to product's quantity.\n"
        "By Current cost : Cost will be divided according to product's current cost.\n"
        "By Weight : Cost will be divided depending on its weight.\n"
        "By Volume : Cost will be divided depending on its volume.",
    )
    price_unit = fields.Float(
        "Cost",
        required=True,
        digits="Product Price",
    )
    company_id = fields.Many2one(
        related="template_id.company_id", store=True, index=True
    )

    _sql_constraints = [
        (
            "product_template_uniq",
            "unique(product_id, template_id)",
            "The product must be unique per Landed Cost Template!",
        ),
        (
            "check_cost_price",
            "CHECK(price_unit != 0)",
            "Landed Cost can't be 0!",
        ),
    ]

    @api.onchange("product_id")
    def onchange_product_id(self):
        product = self.product_id.product_tmpl_id
        self.account_id = product.get_product_accounts()["stock_input"]
        self.split_method = (
            product.split_method_landed_cost or self.split_method or "equal"
        )
        self.price_unit = self.product_id.standard_price or 0.0
