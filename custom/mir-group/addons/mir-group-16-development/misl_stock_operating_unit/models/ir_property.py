
# -*- coding: utf-8 -*-

from odoo import api, fields, models, _


class Property(models.Model):
    _inherit = 'ir.property'

    operating_unit_id = fields.Many2one('operating.unit', string='Operating Unit')
    

    @api.model
    def _set_default(self, name, model, value, company=False, operating_unit=False):
        """ Set the given field's generic value for the given company & operating unit.

        :param name: the field's name
        :param model: the field's model name
        :param value: the field's value
        :param company: the company (record or id)
        :param operating_unit: the operating unit (record or id)
        """
        field_id = self.env['ir.model.fields']._get(model, name).id
        company_id = int(company) if company else False
        operating_unit_id = int(operating_unit) if operating_unit else False
        prop = self.sudo().search([
            ('fields_id', '=', field_id),
            ('company_id', '=', company_id),
            ('res_id', '=', False),
            ('operating_unit_id', '=', operating_unit_id)
        ])


        if prop:
            prop.write({'value': value})
        else:
            prop.create({
                'fields_id': field_id,
                'company_id': company_id,
                'operating_unit_id': operating_unit_id,
                'res_id': False,
                'name': name,
                'value': value,
                'type': self.env[model]._fields[name].type,
            })

