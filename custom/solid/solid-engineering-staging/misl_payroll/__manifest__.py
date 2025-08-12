# -*- coding: utf-8 -*-
{
    'name': "misl_payroll",

    'summary': """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",

    'description': """
        Long description of module's purpose
    """,

    'author': "Mir Info Systems Limited",
    'website': "https://www.mirinfosys.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Uncategorized',
    'version': '16.0.2',

    # any module necessary for this one to work correctly
    'depends': ['base', 'hr', 'hr_payroll', 'hr_contract'],

    # always loaded
    'data': [
        'security/ir.model.access.csv',
        'report/payslip.xml',
        'report/final_settlement_report.xml',
        'views/hr_payslip.xml',
        'views/hr_contract.xml',
        'data/mail_template.xml',
        'wizard/payslip_payment_wizard_view.xml',
        'views/hr_payslip_run_view.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
}
