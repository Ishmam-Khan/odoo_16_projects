from odoo import models, fields, api, _


class HRSection(models.Model):
    _inherit = 'hr.section'

    operating_unit_id = fields.Many2one('operating.unit', string='Operating Unit',
                                        domain="['|', ('company_id', '=', False), ('company_id', '=', company_id)]")
    department_id = fields.Many2one('hr.department', string='Department',
                                    domain="['|', ('company_id', '=', False), ('company_id', '=', company_id), '|', ('operating_unit_id', '=', operating_unit_id), ('operating_unit_id', '=', False)]")
