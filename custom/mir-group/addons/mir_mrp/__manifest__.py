# -*- coding: utf-8 -*-
{
    "name": "Mir Manufacturing",
    "summary": "Manage Your Manufacturing Orders & BOMs",
    "description": """
        Manage your manufacturing orders & BOMs activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Manufacturing/Manufacturing",
    "version": "0.1",
    "depends": ["mrp", "stock", "mir_stock"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "views/res_config_settings_views.xml",
        "views/product_view.xml",
        "views/stock_picking_view.xml",
        "views/mrp_production_view.xml",
    ],
    "sequence": 55,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
