from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    procurement_id = fields.Many2one('procurement.event', string='Procurement', copy=False)


class PurchaseOrderLine(models.Model):
    _inherit = 'purchase.order.line'

    procurement_line_id = fields.Many2one('procurement.event.line', string='Procurement Line', copy=False)
    cs_id = fields.Many2one('comparative.statement', string='Comparative Statement', copy=False)
    payment_term_id = fields.Many2one('account.payment.term', related='order_id.payment_term_id')
    remarks = fields.Char(string='Remarks', readonly=False)

    def action_choose(self):
        if self.cs_id:
            self.cs_id.write(
                {
                    'approved_po': self.order_id.id,
                    'approved_price': self.price_unit,
                    'approved_bidder': self.partner_id.id
                }
            )
        return super(PurchaseOrderLine, self).action_choose()

    def write(self, values):
        for rec in self:
            if rec.cs_id and rec.cs_id.state == 'confirm' and any(key in values for key in ("product_qty", "product_uom", "brand", "origin", "wmon", "price_unit", "remarks")):
                raise ValidationError(_('You Can not change values as the CS has already been approved'))

        return super(PurchaseOrderLine, self).write(values)

