{
    "name": "Money Requisition Management",
    "summary": """
      Money Requisition Management""",
    "description": """
        Money Requisition Management
    """,
    "author": "MISL",
    "website": "",
    "category": "Expense",
    "version": "16.0.0.2",
    "application": False,
    # any module necessary for this one to work correctly
    "depends": [
        "misl_requisition", "account"
    ],
    # always loaded
    "data": [
        "data/money_requisition_sequence.xml",
        "security/requisition_approval_security.xml",
        "security/ir.model.access.csv",
        "data/approval_type.xml",
        "views/inherit_requisition_view.xml",
        "views/inherit_purchase_order_view.xml"

    ],
    "assets": {
        # "web.assets_backend": [
        #     "misl_requisition/static/src/css/custom_style.css",
        # ],
    },
    # only loaded in demonstration mode
    "demo": [
        "demo/demo.xml",
    ],
    "license": "LGPL-3",
}