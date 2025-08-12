import logging

from odoo import _, api, fields, models

_logging = logging.getLogger(__name__)


class MaterialConsumptionLine(models.Model):
    _name = "material.consumption.line"
    _description = "Material Consumption Line"

    name = fields.Text("Description", required=True)
    material_consumption_id = fields.Many2one(
        "material.consumption",
        "Material Consumption Reference",
        required=True,
        index=True,
        ondelete="cascade",
        check_company=True,
    )
    company_id = fields.Many2one(
        related="material_consumption_id.company_id", store=True, index=True
    )
    currency_id = fields.Many2one(related="material_consumption_id.currency_id")
    type = fields.Selection(
        [("add", "Add"), ("remove", "Remove")], "Type", default="add", required=True
    )
    product_id = fields.Many2one(
        "product.product",
        "Product",
        required=True,
        check_company=True,
        domain="[('type', 'in', ['product', 'consu']), '|', ('company_id', '=', company_id), ('company_id', '=', False)]",
    )
    on_hand_qty = fields.Float(digits="Product Unit of Measure", compute="_compute_on_hand_qty", readonly=True,
                               store=True)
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
    price_unit = fields.Float(
        "Unit Price",
        required=True,
        digits="Product Price",
        compute="_compute_price_unit",
        store=True,
    )
    price_subtotal = fields.Float(
        "Subtotal", compute="_compute_price_total_and_subtotal", store=True, digits=0
    )
    price_total = fields.Float(
        "Total", compute="_compute_price_total_and_subtotal", store=True, digits=0
    )
    tax_id = fields.Many2many(
        "account.tax",
        "material_consumption_line_tax",
        "material_consumption_line_id",
        "tax_id",
        "Taxes",
        domain="[('type_tax_use','=','sale'), ('company_id', '=', company_id)]",
        check_company=True,
    )
    location_id = fields.Many2one(
        "stock.location",
        "Source Location",
        compute="_compute_location_id",
        store=True,
        readonly=False,
        precompute=True,
        index=True,
        required=True,
        check_company=True,
    )
    location_dest_id = fields.Many2one(
        "stock.location",
        "Dest. Location",
        compute="_compute_location_id",
        store=True,
        readonly=True,
        precompute=True,
        index=True,
        required=True,
        check_company=True,
    )
    move_id = fields.Many2one("stock.move", "Inventory Move", copy=False, readonly=True)
    lot_id = fields.Many2one(
        "stock.lot",
        "Lot/Serial",
        domain="[('product_id','=', product_id), ('company_id', '=', company_id)]",
        check_company=True,
    )
    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirm", "Confirmed"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        "Status",
        default="draft",
        copy=False,
        readonly=True,
        required=True,
        help="The status of a material consumption line is set automatically to the one of the linked material consumption order.",
    )
    tracking = fields.Selection(
        string="Product Tracking", related="product_id.tracking"
    )

    product_domain_ids = fields.Binary(compute="_compute_product_domain_ids")

    show_price = fields.Boolean(compute="_compute_show_price")

    def _compute_show_price(self):
        for rec in self:
            if self.env.user.has_group("mir_material_consumption.group_material_consumption_accountant"):
                rec.show_price = True
            else:
                rec.show_price = False

    @api.depends("material_consumption_id.consumption_type")
    def _compute_product_domain_ids(self):
        for rec in self:
            fuel_product_categories = self.env["product.category"].search([('is_fuel', '=', True)])
            fuel_products = self.env["product.product"].search([('categ_id', 'in', fuel_product_categories.ids)])
            if rec.material_consumption_id.consumption_type == 'fuel':
                rec.product_domain_ids = fuel_products.ids
            else:
                rec.product_domain_ids = self.env["product.product"].search(
                    [('categ_id', 'not in', fuel_product_categories.ids)]).ids

    @api.depends(
        "price_unit",
        "material_consumption_id",
        "product_uom_qty",
        "product_id",
        "tax_id",
    )
    def _compute_price_total_and_subtotal(self):
        for line in self:
            taxes = line.tax_id.compute_all(
                line.price_unit,
                line.material_consumption_id.pricelist_id.currency_id,
                line.product_uom_qty,
                line.product_id,
                line.material_consumption_id.driver_id,
            )
            line.price_subtotal = taxes["total_excluded"]
            line.price_total = taxes["total_included"]

    @api.depends("product_id")
    def _compute_product_uom(self):
        for line in self:
            line.price_unit = line.product_id.standard_price
            line.product_uom = line.product_id.uom_id.id

    @api.onchange("product_id")
    def _compute_on_hand_qty(self):
        for rec in self:
            rec.on_hand_qty = rec.product_id.with_context(
                warehouse=rec.material_consumption_id.warehouse_id.id).qty_available

    @api.depends("material_consumption_id", "material_consumption_id.warehouse_id")
    def _onchange_warehouse_id(self):
        self._compute_location_id()
        self._compute_on_hand_qty()

    @api.depends(
        "type",
        "material_consumption_id.location_src_id",
        "material_consumption_id.location_dest_id",
    )
    def _compute_location_id(self):
        for line in self:
            # line.on_hand_qty = line.product_id.with_context({'warehouse': line.material_consumption_id.warehouse_id.id}).qty_available

            if not line.type:
                line.location_id = False
                line.location_dest_id = False
            elif line.type == "add":
                line.location_id = line.material_consumption_id.location_src_id
                line.location_dest_id = line.material_consumption_id.location_dest_id
            else:
                line.location_id = line.material_consumption_id.location_dest_id
                line.location_dest_id = (
                    line.env["stock.location"]
                    .search(
                        [
                            ("scrap_location", "=", True),
                            (
                                "company_id",
                                "in",
                                [line.material_consumption_id.company_id.id, False],
                            ),
                        ],
                        limit=1,
                    )
                    .id
                )

    @api.onchange("type")
    def onchange_operation_type(self):
        """On change of operation type it sets source location and destination location.
        @param product: Changed operation type.
        @param guarantee_limit: Guarantee limit of current record.
        @return: Dictionary of values.
        """

        self._compute_location_id()

        if not self.type:
            pass
        elif self.type == "add":
            self.onchange_product_id()
        else:
            self.price_unit = 0.0
            self.tax_id = False

    @api.onchange("material_consumption_id", "product_id", "product_uom_qty", "product_uom")
    def onchange_product_id(self):
        """On change of product it sets product quantity, tax account, name,
        uom of product, unit price and price subtotal."""

        if not self.product_id or not self.product_uom_qty:
            return

        self = self.with_company(self.company_id)

        # warehouse = self.material_consumption_id.warehouse_id
        # self.on_hand_qty = self.product_id.with_context(warehouse=warehouse.id).qty_available if self.product_id else 0

        partner = self.material_consumption_id.driver_id

        if partner:
            self = self.with_context(lang=partner.lang)
        product = self.product_id
        self.name = product.display_name

        if product.description_sale:
            if partner:
                self.name += (
                        "\n"
                        + self.product_id.with_context(lang=partner.lang).description_sale
                )
            else:
                self.name += "\n" + self.product_id.description_sale

        self.price_unit = self.product_id.standard_price if self.product_id else False
