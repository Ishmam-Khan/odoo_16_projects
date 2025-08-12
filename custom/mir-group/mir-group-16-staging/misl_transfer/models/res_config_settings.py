# -*- coding: utf-8 -*-
from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    module_misl_internal_transfer = fields.Boolean(
        "Use Inventory Transfers",
        group="base.group_user,base.group_portal",
        default=True,
    )
    module_misl_employee_transfer = fields.Boolean(
        "Use Employee Transfers", group="base.group_user,base.group_portal"
    )
    module_misl_employee_transfer_operating_unit = fields.Boolean(
        "Use with Operating Unit", group="hr.group_hr_user,base.group_portal"
    )
