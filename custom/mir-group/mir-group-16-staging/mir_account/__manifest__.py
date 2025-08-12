# -*- coding: utf-8 -*-
{
    "name": "Mir Account",
    "summary": "Manage your account (invoices, payments, etc)",
    "description": """
        Manage your account activities
    """,
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Accounting/Accounting",
    "version": "0.1",
    "depends": ["account", "sale_stock", "account_check_printing", "account_accountant"],
    # always loaded
    "data": [
        "security/ir.model.access.csv",
        "security/payment_groups.xml",
        "security/account_groups.xml",
        "data/payment_sms_data.xml",
        "data/ir_cron_data.xml",
        "views/account_move_view.xml",
        "views/stock_picking_view.xml",
        "views/account_payment_view.xml",
        "views/app_menu.xml",
        "views/menu_items.xml",
        "reports/custom_invoice_report.xml"
    ],
    "sequence": 10,
    "installable": True,
    "application": False,
    "license": "LGPL-3",
}
