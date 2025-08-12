# -*- coding: utf-8 -*-
{
    "name": "MISL Employee",
    "summary": """
        Short (1 phrase/line) summary of the module's purpose, used as
        subtitle on modules listing or apps.openerp.com""",
    "description": """
        Long description of module's purpose
    """,
    "author": "My Company",
    "website": "http://www.yourcompany.com",
    "category": "Uncategorized",
    "version": "0.1",
    # any module necessary for this one to work correctly
    "depends": ["hr", "misl_operating_unit"],
    # always loaded
    "data": [
        # 'security/ir.model.access.csv',
        "views/inherit_hr_employee_view.xml",
        "views/inherit_hr_department_views.xml",
        # "views/inherit_section_view.xml",
        # 'wizard/inherit_employee_report_wizard.xml',
        # 'report/inherit_employee_report_template.xml'
    ],
    # only loaded in demonstration mode
    "demo": [
        "demo/demo.xml",
    ],
    "license": "LGPL-3",
}
