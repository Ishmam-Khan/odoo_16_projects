# -*- coding: utf-8 -*-

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    keep_lc_offer = fields.Boolean(
        "Keep L/C Offers",
        group="base.group_user,base.group_portal",
        config_parameter="mir_lc.keep_lc_offer"
    )
