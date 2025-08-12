from odoo import _, api, fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    token_secret = fields.Char(
        string="Token Secret Key", config_parameter="user_token.secret_key"
    )
