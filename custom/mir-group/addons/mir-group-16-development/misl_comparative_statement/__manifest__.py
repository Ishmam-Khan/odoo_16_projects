# -*- coding: utf-8 -*-
{
    "name": "Comparative Statement",
    "summary": """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",
    "description": """
        Long description of module's purpose
    """,
    "author": "MISL",
    "website": "",
    "category": "Purchase",
    "version": "0.1",
    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/15.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    "version": "0.1",
    "application": True,
    # any module necessary for this one to work correctly
    "depends": [
        "base",
        "purchase",
        "product",
        "stock",
        "purchase_requisition_stock",
        "misl_requisition",
        "misl_partner"
    ],
    # always loaded
    "data": [
        "data/procurement_sequence.xml",
        "security/groups.xml",
        "security/ir.model.access.csv",
        "security/rules.xml",
        "views/cs_views.xml",
        "views/cs_sequence.xml",
        # "views/inherit_purchase_requisition_view.xml",

        "views/cs_form_format.xml",
        "report/cs_form.xml",
        "report/report_cs_requisition.xml",
        "views/procurement_event_views.xml",
        "views/inherit_master_requisition.xml",
        "views/inherit_purchase_views.xml"
    ],
    "license": "LGPL-3",

    # 'assets': {
    #     'web.assets_backend': [
    #         'misl_comparative_statement/static/src/*/**.js',
    #         'misl_comparative_statement/static/src/views/*/**.js',
    #     ],
    # },
    # only loaded in demonstration mode
}
