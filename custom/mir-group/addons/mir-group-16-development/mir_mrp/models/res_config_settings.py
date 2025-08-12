# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    auto_mrp = fields.Boolean(
        related="company_id.auto_mrp",
        string="Auto Manufacturing Orders",
        readonly=False,
    )


class Company(models.Model):
    _inherit = "res.company"

    auto_mrp = fields.Boolean(default=False)
