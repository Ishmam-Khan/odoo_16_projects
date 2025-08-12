# -*- coding: utf-8 -*-
{
    "name": "Mir Sales",
    "summary": "Manage Sales Orders",
    "description": """
        Manage your sales activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Sales/Sales",
    "version": "0.1",
    "depends": ["sale", "sale_margin", "account", "sale_stock", "mrp", "mir_stock"],
    # always loaded
    "data": [
        "security/sales_security.xml",
        "security/ir.model.access.csv",
        "data/partner_serial_sequence.xml",
        "views/sale_order_view.xml",
        "views/res_partner_view.xml",
    ],
    "application": False,
    "installable": True,
    "license": "LGPL-3",
}
