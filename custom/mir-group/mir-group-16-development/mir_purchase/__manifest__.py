# -*- coding: utf-8 -*-
{
    "name": "Mir Purchase",
    "summary": "Manage Purchase Orders",
    "description": """
        Manage your purchase activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Inventory/Purchase",
    "version": "0.1",
    "depends": ["purchase", "purchase_stock", "purchase_requisition", "purchase_mrp", "mir_stock"],
    # always loaded
    "data": [
        "security/purchase_security.xml",
        "security/ir.model.access.csv",
        "views/purchase_order_views.xml",
        "views/stock_picking_views.xml",
        "security/menus.xml"
    ],
    "sequence": 35,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
