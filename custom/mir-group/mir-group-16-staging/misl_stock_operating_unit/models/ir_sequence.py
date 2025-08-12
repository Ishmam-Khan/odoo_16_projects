# -*- coding: utf-8 -*-
from odoo import api, fields, models, _


class IrSequence(models.Model):
    """ Sequence model.

    The sequence model allows to define and use so-called sequence objects.
    Such objects are used to generate unique identifiers in a transaction-safe
    way.

    """
    _inherit = 'ir.sequence'

    operating_unit_id = fields.Many2one('operating.unit', string='Operating Unit')
