# -*- coding: utf-8 -*-
{
    "name": "MISL Transfer",
    "summary": "Create and validate transfer requests",
    "description": """
        Manage your transfer activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Human Resources",
    "version": "16.0.0.1",
    "depends": ["base", "mir_stock"],
    # always loaded
    "data": [
        # "security/ir.model.access.csv",
        "views/transfer.xml",
        "views/res_config_settings_views.xml",
    ],
    "application": True,
    "license": "LGPL-3",
}
