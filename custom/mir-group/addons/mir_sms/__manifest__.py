# -*- coding: utf-8 -*-
{
    "name": "Mir SMS",
    "summary": """
        Mir SMS Management system.""",
    "description": """
        Module to manage Mir SMS geration and distribution System.
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/11.0/odoo/addons/base/module/module_data.xml
    # for the full list
    "category": "SMS",
    "version": "0.1",
    # any module necessary for this one to work correctly
    "depends": ["base", "mail", "sms", "stock_sms"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "data/csms_sequence.xml",
        "views/mir_sms_gateway_views.xml",
        "wizard/connection_test_view.xml",
    ],
    "application": False,
    "installable": True,
    "license": "LGPL-3",
}
