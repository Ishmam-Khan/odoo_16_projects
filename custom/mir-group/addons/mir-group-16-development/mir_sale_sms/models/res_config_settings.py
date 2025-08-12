# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    sales_sms_confirmation = fields.Boolean(
        related='company_id.sales_sms_confirmation',
        string='Sales Confirmation SMS', readonly=False)
    sales_sms_confirmation_template_id = fields.Many2one(
        related='company_id.sales_sms_confirmation_template_id', readonly=False)
