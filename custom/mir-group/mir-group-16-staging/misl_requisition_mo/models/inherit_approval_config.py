from odoo import fields, models


class ApprovalConfig(models.Model):
    _inherit = "approval.config"

    # approval_type = fields.Selection(selection_add=[
    #     ('manufacture', "Manufacturing"),
    # ])
    create_mo = fields.Boolean(string="Create Manufacturing Order")
