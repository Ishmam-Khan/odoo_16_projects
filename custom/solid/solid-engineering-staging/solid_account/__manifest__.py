# -*- coding: utf-8 -*-
{
    'name': "solid_account",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "My Company",
    'website': "https://www.yourcompany.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Accounting',
    'version': '16.2',

    # any module necessary for this one to work correctly
    'depends': ['base', 'account', 'bi_customer_progress_billing', 'web'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        "security/accounting_groups.xml",
        "security/attachment_groups.xml",
        "report/base_report_template.xml",
        "report/tax_invoice_report.xml",
        "report/payment_report.xml",
        "report/vendor_bill.xml",
        "views/account_move.xml",
        "views/res_partner_view.xml",
        "views/res_company_view.xml",
        "views/account_payment.xml",
        "views/res_users.xml",
        "views/account_move_line.xml",
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
