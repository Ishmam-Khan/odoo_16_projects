# -*- coding: utf-8 -*-
{
    "name": "Mir LC",
    "summary": "Manage Foreign Purchase With Landed Cost",
    "description": """
        Manage your foreign purchase activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Inventory/Purchase",
    "version": "0.1",
    "depends": ["purchase", "stock", "stock_landed_costs", "misl_requisition"],
    # always loaded
    "data": [
        "security/lc_groups.xml",
        "security/ir.model.access.csv",
        "security/lc_security.xml",
        "data/lc_sequence.xml",
        "views/res_config_settings_views.xml",
        "views/menu_items.xml",
        "views/letter_credit_views.xml",
        "views/purchase_order_view.xml",
        "views/landed_cost_template_views.xml",
        "views/stock_landed_cost_view.xml",
        "views/requisition_master_view.xml",

        "wizard/letter_of_credit_wizard_view.xml",
        "report/mir_lc_wizard_report.xml",
    ],
    "sequence": 35,
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
