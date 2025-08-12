# -*- coding: utf-8 -*-
{
    "name": "MISL Stock Operating Unit",
    "summary": """
        Add operating unit to your inventory operations. """,
    "description": """
        Manage your stock and logistics activities with operating unit.
    """,
    "author": "Ergo Ventures Ltd.",
    "website": "https://ergo-ventures.com",
    "category": "Inventory/Inventory",
    "version": "16.0.0.1",
    # any module necessary for this one to work correctly
    "depends": ["misl_operating_unit", "stock"],
    # always loaded
    "data": [
        # 'security/ir.model.access.csv',
        "data/warehouse_data.xml",
        "views/views.xml"
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
    "license": "LGPL-3",
}
