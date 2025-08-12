# -*- coding: utf-8 -*-
{
    "name": "Mir MRP Unbuild",
    "summary": "Adjustment Calculation for Unbuild Process",
    "description": """
        Adjustment Calculation for Unbuild Process
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Manufacturing",
    "version": "16.0.0.1",
    "depends": ["mrp", "stock_account", "mrp_account"],
    # always loaded
    "data": [
            "views/mrp_unbuild_views.xml"
    ],
    "sequence": 10,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}