# -*- coding: utf-8 -*-
{
    "name": "Mir Inventory",
    "summary": "Manage your inventory",
    "description": """
        Manage your inventory activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Inventory/Inventory",
    "version": "0.1",
    "depends": ["stock", "sale_stock", "quality_control", "mir_account"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "security/warehouse_security.xml",
        "security/stock_groups.xml",
        "data/stock_delivery_sms_template.xml",
        "views/res_config_settings_views.xml",
        "views/res_users_view.xml",
        "views/stock_picking_view.xml",
        "views/product_category_view.xml",
        "views/customer_delivery_view.xml",
        "views/quality_views.xml",
        "views/stock_location_view.xml",
        "report/mrr_print_template.xml",
        "report/inventory_report.xml",
        "wizard/inventory_wizard.xml",
    ],
    "sequence": 25,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
