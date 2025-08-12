from odoo import fields, models, api, _


class HrDepartment(models.Model):
    _inherit = 'hr.department'

    operating_unit_id = fields.Many2one('operating.unit', string='Operating Unit')

