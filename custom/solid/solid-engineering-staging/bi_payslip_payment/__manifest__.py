# -*- coding: utf-8 -*-
# Part of BrowseInfo. See LICENSE file for full copyright and licensing details.
{
    'name': "Register Payment for Payslip",
    'version': '16.0.0.1',
    'category': 'Human Resources',
    'summary': "Register Payment for Employee Payslip Payment payroll payslip payment hr payslip payment payslip payment registration payslip payment advise payroll payslip advise batch payslip payment create payment for payslip generate payment for payslip payment",
    'description': """
        
        Employee Payslip Payment in odoo,
        Multiple Payslip Payment in odoo,
        Different Payment Journal in odoo,
        Partial Payment of Payslip in odoo,
        Full Payment of Payslip in odoo,
        Paid State Once Payment Done in odoo,

    """,
    'author': 'BrowseInfo',
    "price": 20,
    "currency": 'EUR',
    'website': 'https://www.browseinfo.in',
    'depends': ['base', 'hr_payroll', 'account'],
    'data': [
        'security/ir.model.access.csv',
        'wizard/payslip_payment_wizard_views.xml',
        'views/hr_payslip_views.xml'
    ],
    'license': 'OPL-1',
    'installable': True,
    'auto_install': False,
    'live_test_url':'https://youtu.be/sCfjLah_Hxg',
    "images":['static/description/Banner.gif'],
}
