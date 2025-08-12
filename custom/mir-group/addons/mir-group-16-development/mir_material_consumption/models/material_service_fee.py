import logging

from odoo import _, api, fields, models


_logging = logging.getLogger(__name__)


class MaterialServiceFee(models.Model):
    _name = "material.service.fee"
    _description = "Material Service Fee"

    material_consumption_id = fields.Many2one(
        "material.consumption",
        "Material Consumption Reference",
        index=True,
        ondelete="cascade",
        required=True,
    )
    company_id = fields.Many2one(
        related="material_consumption_id.company_id", index=True, store=True
    )
    currency_id = fields.Many2one(related="material_consumption_id.currency_id")
    name = fields.Text("Description", index=True, required=True)
    product_id = fields.Many2one(
        "product.product",
        "Product",
        check_company=True,
        domain="[('type', '=', 'service'), '|', ('company_id', '=', company_id), ('company_id', '=', False)]",
    )
    product_uom_qty = fields.Float(
        "Quantity", default=1.0, digits="Product Unit of Measure", required=True
    )
    product_uom = fields.Many2one(
        "uom.uom",
        "Product Unit of Measure",
        compute="_compute_product_uom",
        store=True,
        readonly=False,
        precompute=True,
        required=True,
        domain="[('category_id', '=', product_uom_category_id)]",
    )
    product_uom_category_id = fields.Many2one(related="product_id.uom_id.category_id")
    price_unit = fields.Float("Unit Price", required=True, digits="Product Price")
    price_subtotal = fields.Float(
        "Subtotal", compute="_compute_price_total_and_subtotal", store=True, digits=0
    )
    price_total = fields.Float(
        "Total", compute="_compute_price_total_and_subtotal", store=True, digits=0
    )
    tax_id = fields.Many2many(
        "account.tax",
        "material_service_fee_line_tax",
        "material_service_fee_line_id",
        "tax_id",
        "Taxes",
        domain="[('type_tax_use','=','sale'), ('company_id', '=', company_id)]",
        check_company=True,
    )

    @api.depends(
        "price_unit",
        "material_consumption_id",
        "product_uom_qty",
        "product_id",
        "tax_id",
    )
    def _compute_price_total_and_subtotal(self):
        for fee in self:
            taxes = fee.tax_id.compute_all(
                fee.price_unit,
                fee.material_consumption_id.pricelist_id.currency_id,
                fee.product_uom_qty,
                fee.product_id,
                fee.material_consumption_id.driver_id,
            )
            fee.price_subtotal = taxes["total_excluded"]
            fee.price_total = taxes["total_included"]

    @api.depends("product_id")
    def _compute_product_uom(self):
        for line in self:
            line.product_uom = line.product_id.uom_id.id

    @api.onchange("material_consumption_id", "product_id", "product_uom_qty")
    def onchange_product_id(self):
        """On change of product it sets product quantity, tax account, name,
        uom of product, unit price and price subtotal."""

        if not self.product_id:
            return

        self = self.with_company(self.company_id)

        partner = self.material_consumption_id.driver_id
        pricelist = self.material_consumption_id.pricelist_id

        if partner:
            self.name = self.product_id.with_context(lang=partner.lang).display_name
        else:
            self.name = self.product_id.display_name
        self.product_uom = self.product_id.uom_id.id

        if self.product_id.description_sale:
            if partner:
                self.name += (
                    "\n"
                    + self.product_id.with_context(lang=partner.lang).description_sale
                )
            else:
                self.name += "\n" + self.product_id.description_sale

        warning = False

        if not pricelist:
            warning = {
                "title": _("No pricelist found."),
                "message": _(
                    "You have to select a pricelist in the Repair form !\n Please set one before choosing a product."
                ),
            }

            return {"warning": warning}
        else:
            self._onchange_product_uom()

    @api.onchange("product_uom")
    def _onchange_product_uom(self):
        pricelist = self.material_consumption_id.pricelist_id

        if pricelist and self.product_id:
            price = pricelist._get_product_price(
                self.product_id, self.product_uom_qty, uom=self.product_uom
            )

            if price is False:
                warning = {
                    "title": _("No valid pricelist line found."),
                    "message": _(
                        "Couldn't find a pricelist line matching this product and quantity.\nYou have to change either the product, the quantity or the pricelist."
                    ),
                }

                return {"warning": warning}
            else:
                self.price_unit = price
