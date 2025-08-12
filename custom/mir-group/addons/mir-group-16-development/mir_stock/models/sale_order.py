from odoo import fields, models, api


class SaleOrder(models.Model):
    _inherit = "sale.order"

    product_type = fields.Selection(
        string="Product Type",
        selection=[("bag", "By Bag"), ("bulk", "In Bulk")],
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    transport_mode = fields.Selection(
        string="Transport Mode",
        selection=[
            ("customer", "Party Carrying (Road)"),
            ("pcriver", "Party Carrying (River)"),
            ("company", "Company Carrying (Road)"),
            ("ccriver", "Company Carrying (River)"),
        ],
        default="customer",
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    so_reference = fields.Char(
        string="SO/WO Reference",
        states={"sale": [("readonly", True)], "done": [("readonly", True)]},
    )
