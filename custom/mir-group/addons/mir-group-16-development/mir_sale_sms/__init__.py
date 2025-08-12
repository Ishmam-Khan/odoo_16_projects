# -*- coding: utf-8 -*-
from . import models

from odoo import api, SUPERUSER_ID


def _assign_default_sms_template_sale_id(cr, registry):
    env = api.Environment(cr, SUPERUSER_ID, {})
    company_ids_without_default_sms_template_id = env['res.company'].search([
        ('sales_sms_confirmation_template_id', '=', False)
    ])
    default_sms_template_id = env.ref('mir_sale_sms.sales_confirm_sms_template', raise_if_not_found=False)
    if default_sms_template_id:
        company_ids_without_default_sms_template_id.write({
            'sales_sms_confirmation_template_id': default_sms_template_id.id,
        })
