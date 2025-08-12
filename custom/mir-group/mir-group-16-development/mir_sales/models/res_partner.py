from odoo import _, fields, models


class ResPartner(models.Model):
    _inherit = "res.partner"

    customer_serial_number = fields.Char(
        string="Customer Serial Number",
        readonly=True,
        default=lambda self: self.env["ir.sequence"].next_by_code(
            "res.partner.serial.number"
        )
        or _("New"),
    )
    customer_category_type = fields.Selection(
        string="Customer Category",
        selection=[
            ("trade", "Trade Sale"),
            ("corporate", "Corporate Sale"),
            ("cash", "Cash Reference Sale"),
            ("user", "End User"),
        ],
        default="trade",
    )

    approval_type = fields.Selection(
        string="Approval Type",
        selection=[("new", "New"), ("approved", "Approved")],
        default="new",
    )
