{
    "name": "Operating Unit Wise Requisition Management",
    "summary": """
       Operating Unit Wise Requisition Management""",
    "description": """
        Create Requisition and access Requisition operating unit wise
    """,
    "author": "MISL",
    "website": "",
    "category": "Procurement",
    "version": "16.0.0.1",
    "application": False,
    # any module necessary for this one to work correctly
    "depends": [
        "misl_requisition",
        "misl_operating_unit",
        "misl_employee_operating_unit",
        "misl_stock_operating_unit"
    ],
    # always loaded
    "data": [
        "views/inherit_purchase_order_view.xml",
        "views/inherit_requisition_views.xml"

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