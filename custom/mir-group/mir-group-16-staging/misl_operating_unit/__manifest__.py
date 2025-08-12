# -*- coding: utf-8 -*-
{
    "name": "MISL Company",
    "summary": """
        Multilevel Company with Operating Units: Branch, Project""",
    "description": """
       Multilevel Company with Operating Units:
        --> Branch
        --> Project
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://ergo-ventures.com",
    "category": "Base",
    "version": "0.1",
    # any module necessary for this one to work correctly
    "depends": ["base", "web"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "security/base_security.xml",
        "views/res_partner_from_view.xml",
        "views/operating_unit_views.xml",
        "views/res_company.xml",
        "views/companies_tree.xml",
        "views/res_config_settings_views.xml",
        "views/res_users_view.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "misl_operating_unit/static/src/js/companies_tree.js",
            "misl_operating_unit/static/src/scss/companies_tree.scss",
        ],
        "web.assets_qweb": [
            "misl_operating_unit/static/src/xml/companies_tree.xml",
        ],
    },
    "application": True,
    "license": "LGPL-3",
}
