from odoo import _, api, models
from odoo.exceptions import UserError, ValidationError


class StockQuant(models.Model):
    _inherit = "stock.quant"

    @api.constrains("quantity")
    def _prevent_negative_inventory(self):
        out_of_stock_products = self.filtered(
            lambda q: q.quantity < 0.0 and q.location_id.usage == "internal"
        )

        if out_of_stock_products:
            raise ValidationError(
                _(
                    f"The following products are out of stock: {', '.join(out_of_stock_products.mapped('product_id.display_name'))}"
                )
            )


class StockPicking(models.Model):
    _inherit = "stock.picking"

    # def button_validate(self):
    #     self.validate_availability()
    #     res = super().button_validate()
    #
    #     return res
    #
    # def validate_availability(self):
    #     for rec in self:
    #         rec.sudo().action_assign()
    #         out_of_stock_products = rec.move_ids.filtered(
    #             lambda line: line.product_uom_qty > line.reserved_availability
    #         )
    #
    #         if out_of_stock_products:
    #             raise ValidationError(
    #                 _(
    #                     f"The following products are out of stock: {', '.join(out_of_stock_products.mapped('product_id.display_name'))}"
    #                 )
    #             )

    def button_create_mo(self):
        self.ensure_one()

        if not self.company_id.auto_mrp:
            raise UserError("Auto Manufacturing is disabled for this company")

        moves = self.move_ids.filtered(lambda s: s.auto_mo_bom_id and s.state != 'done')

        if not moves:
            raise UserError("No products with Auto Manufacturing enabled were found.")

        self.action_assign()
        create_mos = []

        for line in moves:
            on_hand_qty = self.get_available_qty(
                self.location_id.id, line.product_id.id, line.product_uom
            )
            qty = line.quantity_done - line.reserved_availability - on_hand_qty

            if qty > 0.0:
                vals = {
                    "product_tmpl_id": line.product_id.product_tmpl_id.id,
                    "product_id": line.product_id.id,
                    "bom_id": line.auto_mo_bom_id.id,
                    "product_qty": qty,
                    "qty_producing": qty,
                    "product_uom_id": line.product_uom.id,
                    "location_src_id": line.location_id.id,
                    "location_dest_id": line.location_id.id,
                    "origin": f"{self.sale_id.name if self.sale_id else self.origin} - {self.name}",
                    "user_id": self.env.user.id,
                    "company_id": self.company_id.id,
                }
                create_mos.append(vals)

        if not create_mos:
            raise UserError("All products have enough stock.")

        orders = self.env["mrp.production"].sudo().create(create_mos)

        self.mo_action_assign(orders)

        for order in orders:
            order = order.sudo()

            order.qty_producing = order.product_qty

            for line in order.move_raw_ids:
                line.quantity_done = line.product_uom_qty
            order.button_mark_done()
            order.message_post(
                body=_(
                    "This order has been created automatically from %s.",
                    self._get_html_link(),
                )
            )
            self.sudo().message_post(
                body=_(
                    "The manufacturing order %s has been created.",
                    order._get_html_link(),
                )
            )
        self.sudo().action_assign()


    def get_available_qty(self, location_id: int, product_id: int, uom) -> float:
        quant = self.env["stock.quant"].search(
            [("location_id", "=", location_id), ("product_id", "=", product_id)]
        )
        qty = (
            quant.available_quantity

            if quant.product_uom_id == uom
            else quant.product_uom_id._compute_quantity(
                quant.available_quantity, uom, rounding_method="HALF-UP"
            )
        )

        return qty

    def mo_action_assign(self, mo_ids):
        for rec in mo_ids:
            out_of_stock_products = rec.move_raw_ids.filtered(
                lambda line: line.product_uom_qty
                > self.get_available_qty(
                    line.location_id.id, line.product_id.id, line.product_uom
                )
            )

            if out_of_stock_products:
                raise ValidationError(
                    _(
                        f"The following raw materials are out of stock: {', '.join(out_of_stock_products.mapped('product_id.display_name'))}"
                    )
                )
            rec.sudo().action_assign()
            rec.sudo().action_confirm()
