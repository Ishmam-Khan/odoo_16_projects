# -*- coding: utf-8 -*-
{
    'name': "Mir Receipt",

    'summary': """
        This module is for receipts only""",

    'description': """
        Manage all the receipts
    """,

    'author': "Mir Info Systems Ltd.",
    'website': "https://www.mirinfosys.com",

    'category': 'Inventory',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'stock', 'mir_stock'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/receipt.xml',
    ],
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
