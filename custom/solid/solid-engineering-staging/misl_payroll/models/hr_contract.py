from odoo import api, fields, models


class HrPayslip(models.Model):
    _inherit = 'hr.contract'

    ot1_rate = fields.Float(string="OT1 Rate", default=1.25)
    ot2_rate = fields.Float(string="OT2 Rate", default=1.50)
