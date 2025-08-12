from odoo import api, fields, models
from odoo.exceptions import UserError


class ResPartner(models.Model):
    _inherit = 'res.partner'

    tax_card = fields.Char(string='Tax Card No')
    contact_person_name = fields.Char(string='Name')
    contact_person_no = fields.Char(string='Number')
    contact_person_mail = fields.Char(string='Email')
    cr_id_number = fields.Char(string='CR/ID Number')

    @api.model
    def create(self, vals):
        if not vals.get('cr_id_number'):
            raise UserError("CR/ID Number is required!")

        return super(ResPartner, self).create(vals)
