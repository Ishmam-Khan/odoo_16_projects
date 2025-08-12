from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class PurchaseOrder(models.Model):
    _inherit = "purchase.order"

    po_reference = fields.Char(
        string="PO Reference",
        states={"purchase": [("readonly", True)], "done": [("readonly", True)]},
    )

    # private information for private group (group_purchase_private)
    amount_tax = fields.Monetary(groups="mir_purchase.group_purchase_private")
    amount_total = fields.Monetary(groups="mir_purchase.group_purchase_private")
    amount_untaxed = fields.Monetary(groups="mir_purchase.group_purchase_private")
    tax_totals = fields.Binary(groups="mir_purchase.group_purchase_private")

    has_private_access = fields.Boolean(compute="_compute_has_private_access")

    @api.depends("user_id")
    def _compute_has_private_access(self):
        for rec in self:
            rec.has_private_access = self.env.user.has_group("mir_purchase.group_purchase_private")

    def batch_approve(self):
        for rec in self:
            if rec.state != 'to approve':
                raise ValidationError(_('You cannot approve this order'))
            rec.button_approve()


class PurchaseOrderLine(models.Model):
    _inherit = "purchase.order.line"

    # private information for private group (group_purchase_private)
    # price_unit = fields.Float(groups="mir_purchase.group_purchase_private")
    price_subtotal = fields.Monetary()
    price_total = fields.Monetary()
    price_tax = fields.Float()
    # taxes_id = fields.Many2many(groups="mir_purchase.group_purchase_private")

    def _prepare_stock_move_vals(self, picking, price_unit, product_uom_qty, product_uom):
        res = super()._prepare_stock_move_vals(picking, price_unit, product_uom_qty, product_uom)
        res['product_uom'] = self.product_uom.id
        res['product_uom_qty'] = self.product_qty
        return res
