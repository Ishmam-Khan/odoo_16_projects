from odoo import models, fields, api


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    money_requisition_id = fields.Many2one('requisition.master', string='Money Requisition', copy=False, tracking=True)