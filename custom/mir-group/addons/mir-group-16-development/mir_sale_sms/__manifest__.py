# -*- coding: utf-8 -*-
# Part of Odoo. See LICENSE file for full copyright and licensing details.

{
    'name': "Sales - SMS",
    'summary': 'Send text messages when sale order is confirmed',
    'description': "Send text messages when sale order is confirmed",
    'category': 'SMS',
    'version': '1.0',
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",

    'depends': ['sale', 'sms', 'mir_sms'],
    'data': [
        # 'security/ir.model.access.csv',
        'data/sms_data.xml',
        'views/res_config_settings_views.xml',
    ],
    'auto_install': False,
    'post_init_hook': '_assign_default_sms_template_sale_id',
    "application": False,
    "installable": True,
    "license": "LGPL-3",
}
