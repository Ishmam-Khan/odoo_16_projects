# -*- coding: utf-8 -*-

# from odoo import models, fields, api


# class mir_delivery(models.Model):
#     _name = 'mir_delivery.mir_delivery'
#     _description = 'mir_delivery.mir_delivery'

#     name = fields.Char()
#     value = fields.Integer()
#     value2 = fields.Float(compute="_value_pc", store=True)
#     description = fields.Text()
#
#     @api.depends('value')
#     def _value_pc(self):
#         for record in self:
#             record.value2 = float(record.value) / 100
