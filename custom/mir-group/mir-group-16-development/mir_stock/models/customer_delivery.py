from odoo import models, api, fields


class CustomerDelivery(models.Model):
    _name = 'customer.delivery'
    _description = 'Customer Delivery'

    name = fields.Char(string='Name')
    customer_address = fields.Text(string='Customer Address')
    partner_id = fields.Many2one('res.partner', string='Customer')

    def name_get(self):
        res = []
        for rec in self:
            res.append((rec.id, f"{rec.name}, {rec.customer_address}"))
        return res
