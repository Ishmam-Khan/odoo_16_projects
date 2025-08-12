# -*- coding: utf-8 -*-
{
    'name': "Mir Challan Dot Print",

    'summary': """
         Mir Block and MCPL challan dot print generator""",

    'description': """
        Generate print report for Mir Block and MCPL Challan Dot Print.
    """,

    'author': "Mir Info Systems Ltd.",
    'website': "http://www.mirinfosys.com",

    # Categories can be used to filter modules in modules listing
    # Check https://github.com/odoo/odoo/blob/16.0/odoo/addons/base/data/ir_module_category_data.xml
    # for the full list
    'category': 'Report',
    'version': '0.1',

    # any module necessary for this one to work correctly
    'depends': ['base', 'stock', 'mir_stock'],

    # always loaded
    'data': [
        # 'security/ir.model.access.csv',
        'views/res_config_settings_views.xml',
        'views/stock_picking_view.xml',
        'report/custom_dot_print_report.xml',
        'report/mir_block_challan_dot_report.xml',
        'report/mir_mcpl_challan_dot_print.xml',
        'report/mir_cement_dot_challan.xml',
    ],
    # only loaded in demonstration mode
    'demo': [
        'demo/demo.xml',
    ],
    'assets': {
        'web.assets_backend': [
            'mir_challan_dot_print/static/css/cement_challan.css',
        ],
    },

}
