# -*- coding: utf-8 -*-
from odoo import fields, models


class Warehouse(models.Model):
    _inherit = "stock.warehouse"

    operating_unit_id = fields.Many2one(
        'operating.unit', 'Operating Unit',
        index=True, store=True,
        ondelete='restrict',
        help='The operating unit is automatically set from your user preferences.')

    def _get_locations_values(self, vals, code=False):
        result = super(Warehouse, self)._get_locations_values(vals, code=code)
        for data in result:
            result[data]['operating_unit_id'] = vals.get('operating_unit_id')

        return result

