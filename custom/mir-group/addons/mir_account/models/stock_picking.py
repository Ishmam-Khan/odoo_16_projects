from odoo import fields, models, api
from odoo.tools import float_is_zero


class StockPicking(models.Model):
    _inherit = "stock.picking"

    account_move_id = fields.Many2one("account.move", string="Invoice", readonly=True, groups="account.group_account_manager")

    def button_validate(self):
        res = super().button_validate()
        for rec in self:
            if rec.picking_type_code == "outgoing" and rec.sale_id:
                rec.sudo().create_invoices()

        return res

    def create_invoices(self):
        self.ensure_one()

        res = self._create_invoices(self.sale_id)

        if self.account_move_id:
            self.account_move_id.action_post()
        return res
        # return self.sale_id.action_view_invoice()
        # return {'type': 'ir.actions.act_window_close'}

    def _create_invoices(self, sale_order):
        self.ensure_one()
        res = sale_order._create_invoices(final=True)

        precision = self.env["decimal.precision"].precision_get(
            "Product Unit of Measure"
        )
        move_lines = self.mapped("move_ids").filtered(lambda rec: rec.sale_line_id)
        sale_line_ids = {}

        invoice_lines = []

        for line in move_lines:
            if sale_line_ids.get(line.sale_line_id.id):
                continue
            sale_line_ids[line.sale_line_id.id] = True

            qty = 0.0

            if line.bom_line_id:
                qty_divisor = (
                    line.bom_line_id.product_qty / line.bom_line_id.bom_id.product_qty
                )
                invoice_line_qty = line.product_uom_qty / qty_divisor

                qty = line.bom_line_id.bom_id.product_uom_id._compute_quantity(
                    invoice_line_qty,
                    line.sale_line_id.product_uom,
                    rounding_method="HALF-UP",
                )
            else:
                qty = line.product_uom._compute_quantity(
                    line.product_uom_qty,
                    line.sale_line_id.product_uom,
                    rounding_method="HALF-UP",
                )

            if not float_is_zero(qty, precision_digits=precision):
                vals = line.sale_line_id._prepare_invoice_line(quantity=qty)
                invoice_lines.append((0, 0, vals))

        res.invoice_line_ids = False
        res.update(
            {
                "invoice_line_ids": invoice_lines,
                "sale_id": sale_order.id,
                "stock_picking_ids": [(6, 0, [self.id])],
            }
        )

        return res
