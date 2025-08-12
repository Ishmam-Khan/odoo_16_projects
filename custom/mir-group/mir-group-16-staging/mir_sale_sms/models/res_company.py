# -*- coding: utf-8 -*-
from odoo import fields, models


class Company(models.Model):
    _inherit = "res.company"

    def _default_sales_confirmation_sms_template(self):
        try:
            return self.env.ref('mir_sale_sms.sales_confirm_sms_template').id
        except ValueError:
            return False

    sales_sms_confirmation = fields.Boolean(default=True)
    sales_sms_confirmation_template_id = fields.Many2one(
        'sms.template', string="Sales Confirmation SMS Template",
        domain="[('model', '=', 'sale.order')]",
        default=_default_sales_confirmation_sms_template,
        help="SMS sent to the customer once the order is confirmed.")
