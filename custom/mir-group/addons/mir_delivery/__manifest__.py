# -*- coding: utf-8 -*-
{
    'name': "Mir Delivery",

    'summary': """
        This module is for deliveries only""",

    'description': """
        Manage all the deliveries
    """,

    'author': "Mir Info Systems Ltd.",
    'website': "https://www.mirinfosys.com",

    'category': 'Inventory',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'stock', 'mir_stock'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'views/delivery.xml',
        'report/mir_delivery_report.xml',
        'wizard/delivery_wizard.xml',
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
