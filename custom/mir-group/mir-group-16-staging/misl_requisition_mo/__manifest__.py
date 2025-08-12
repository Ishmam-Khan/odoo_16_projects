# -*- coding: utf-8 -*-
{
    "name": "MISL Requisition Manufacture Order",
    "summary": """
                MISL Requisition Manufacture Order
             """,
    "description": """
        MISL Requisition Manufacture Order
    """,
    "author": "MISL",
    "website": "http://www.ergo-ventures.com",
    "category": "Uncategorized",
    "version": "16.0.0.1",
    "depends": ["misl_requisition", "mrp"],
    # always loaded
    "data": [
        "security/groups.xml",
        "data/requisition_sequences.xml",
        "wizard/mo_wizard_views.xml",
        "security/ir.model.access.csv",
        "data/approval_type.xml",
        "views/inherit_approval_config.xml",
        "views/inherit_requisition_view.xml",
        "views/inherit_mrp_production_views.xml",
    ],
    "license": "LGPL-3",
}
