from odoo import models, fields, api

class RealEstate(models.Model):
    _name = 'real.estate'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Real Estate Module'

    name = fields.Char(string='SL No.', required=True, copy=False, default='New')
    client_type = fields.Many2one(
        'real.estate.type',
        string='Type of Estate'
    )

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('real.estate') or 'New'
        return super(RealEstate, self).create(vals)

    class RealEstateType(models.Model):
        _name = 'real.estate.type'
        _description = 'Real Estate - Type'

        name = fields.Char(string='Estate Type', required=True)
