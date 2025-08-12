# -*- coding: utf-8 -*-
{
    "name": "Mir Fleet",
    "summary": "Manage your fleet and track car costs",
    "description": """Manage your fleet and track car costs""",
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Human Resources/Fleet",
    "version": "0.1",
    "depends": ["fleet", "mir_stock"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "security/record_rules.xml",
        "data/fleet_product.xml",
        "data/fleet_company_sequence.xml",
        "views/fleet_company_views.xml",
        "views/fleet_driver_views.xml",
        "views/stock_picking_view.xml",
    ],
    "sequence": 185,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
