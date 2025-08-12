# -*- coding: utf-8 -*-
{
    "name": "MISL Internal Transfer",
    "summary": "Create and validate internal transfer requests",
    "description": """
        Manage your internal transfer activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Inventory",
    "version": "0.1",
    "depends": ["misl_transfer", "stock", "mir_stock"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "views/internal_transfer.xml",
        "wizard/transfer_wizard_view.xml",
        "report/mir_transfer_report.xml"
        # "views/stock_picking.xml",
    ],
    "application": False,
    "license": "LGPL-3",
}
