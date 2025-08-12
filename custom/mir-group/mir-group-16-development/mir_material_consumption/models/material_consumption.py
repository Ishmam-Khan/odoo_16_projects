import logging
from random import randint

from odoo import _, api, fields, models
from odoo.exceptions import UserError, ValidationError

# from odoo.tools import float_compare

_logging = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = "account.move"

    material_consumption_id = fields.Many2one(
        "material.consumption", check_company=True, tracking=True, invisible=True
    )
    is_reversed = fields.Boolean(default=False, tracking=True, invisible=True)


class StockMove(models.Model):
    _inherit = "stock.move"

    material_consumption_id = fields.Many2one(
        "material.consumption", check_company=True
    )


class MaterialConsumption(models.Model):
    _name = "material.consumption"
    _description = "Material Consumption"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "priority desc, create_date desc"

    name = fields.Char(
        string="Reference",
        readonly=True,
        required=True,
        default=lambda s: _("New"),
        index="trigram",
        copy=False,
    )

    effective_date = fields.Datetime(
        string="Effective Date",
        readonly=True)

    state = fields.Selection(
        [
            ("draft", "Draft"),
            ("confirm", "Confirmed"),
            ("done", "Done"),
            ("cancel", "Cancelled"),
        ],
        string="State",
        index=True,
        tracking=True,
        copy=False,
        default="draft",
        readonly=True,
        help="* The 'Draft' status is used when a user is encoding a new and unconfirmed material consumption order.\n"
             "* The 'Confirmed' status is used when a user confirms the material consumption order.\n"
             "* The 'Done' status is set when the material consumption is completed.\n"
             "* The 'Cancelled' status is used when user cancel the material consumption order.",
    )
    consumption_type = fields.Selection(
        [
            ("fuel", "Fuel Consumption"),
            ("repair", "Repair Consumption"),
        ],
        string="Consumption Type",
        index=True,
        tracking=True,
        copy=False,
        default="fuel",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    equipment_type_id = fields.Many2one(
        "equipment.type",
        string="Equipment Type",
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        default=lambda s: s.env.ref("mir_material_consumption.fleet_vehicle").id,
    )
    is_equipment = fields.Boolean(
        string="Is Equipment",
        invisible=True,
        compute="_compute_is_equipment",
        store=True,
        default=False,
    )

    vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        domain="['|',('company_id', '=', company_id),('company_id', '=', False)]",
        check_company=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    equipment_id = fields.Many2one(
        "mir.equipment",
        string="Equipment",
        domain="[('equipment_type_id', '=', equipment_type_id),'|',('company_id', '=', company_id),('company_id', '=', False)]",
        readonly=True,
        check_company=True,
        states={"draft": [("readonly", False)]},
    )

    ref_entity_id = fields.Reference(
        selection=[
            ("mir.equipment", "Equipment"),
            ("fleet.vehicle", "Vehicle"),
        ],
        string="Entity",
        tracking=True,
        required=True,
        check_company=True,
        readonly=True,
        compute="_onchange_equipment_type_id",
        invisible=True,
    )

    driver_id = fields.Many2one(
        "res.partner",
        domain="[('is_driver', '=', True), '|',('company_id', '=', company_id), ('company_id', '=', False)]",
        string="Driver",
        tracking=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    odometer_value = fields.Float(string="Odometer Value", tracking=True)

    company_id = fields.Many2one(
        "res.company",
        "Company",
        readonly=True,
        required=True,
        index=True,
        default=lambda self: self.env.company,
        states={"draft": [("readonly", False)]},
    )

    warehouse_id = fields.Many2one(
        "stock.warehouse",
        "Warehouse",
        domain="['|',('company_id', '=', company_id), ('company_id', '=', False)]",
        required=True,
        check_company=True,
        index=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
        help="Location where the system will look for components.",
    )
    location_src_id = fields.Many2one(
        "stock.location",
        "Source Location",
        related="warehouse_id.lot_stock_id",
        help="Location where the system will look for components.",
        required=True,
        tracking=True,
    )
    location_dest_id = fields.Many2one(
        "stock.location",
        string="Destination Location",
        readonly=True,
        help="Location where the system will stock the used products.",
        required=True,
        tracking=True,
    )
    account_id = fields.Many2one(
        "account.account",
        string="Consumption Account",
        required=True,
        domain="[('account_type', 'not in', ('asset_receivable', 'liability_payable', 'asset_cash', 'liability_credit_dard')), ('company_id', '=', current_company_id)]",
        tracking=True,
        readonly=True,
    )
    # journal_id = fields.Many2one("account.journal", readonly=True, string="Journal")

    date = fields.Datetime(
        "Date",
        copy=False,
        default=fields.Datetime.now,
        index=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )

    date_expected = fields.Datetime(
        "Date Expected",
        copy=False,
        default=fields.Datetime.now,
        index=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )

    notes = fields.Text(
        string="Notes",
        readonly=True,
        states={"draft": [("readonly", False)]},
    )

    # additional fields
    operations = fields.One2many(
        "material.consumption.line",
        "material_consumption_id",
        "Operations",
        copy=True,
        tracking=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    pricelist_id = fields.Many2one(
        "product.pricelist",
        "Pricelist",
        default=lambda self: self.env["product.pricelist"]
        .search([("company_id", "in", [self.env.company.id, False])], limit=1)
        .id,
        help="Pricelist of the selected partner.",
        check_company=True,
    )
    currency_id = fields.Many2one(related="pricelist_id.currency_id")
    move_ids = fields.One2many(
        "stock.move",
        "material_consumption_id",
        "Inventory Moves",
        copy=False,
        readonly=True,
        tracking=True,
        check_company=True,
    )
    fees_lines = fields.One2many(
        "material.service.fee",
        "material_consumption_id",
        "Service Fees",
        copy=True,
        states={"done": [("readonly", True)]},
    )
    internal_notes = fields.Html("Internal Notes")
    user_id = fields.Many2one(
        "res.users",
        string="Responsible",
        default=lambda self: self.env.user,
        check_company=True,
        required=True,
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    amount_untaxed = fields.Float(
        "Untaxed Amount", compute="_amount_untaxed", store=True
    )
    amount_tax = fields.Float("Taxes", compute="_amount_tax", store=True)
    amount_total = fields.Float("Total", compute="_amount_total", store=True)
    priority = fields.Selection(
        [("0", "Normal"), ("1", "Urgent")], default="0", string="Priority"
    )
    tag_ids = fields.Many2many("consumption.tags", string="Tags")

    reference = fields.Char(string='Reference')

    show_price = fields.Boolean(compute="_compute_show_price")

    _sql_constraints = [
        ("name", "unique (name)", "The name of the Consumption Order must be unique!"),
    ]

    def _compute_show_price(self):
        for rec in self:
            if self.env.user.has_group("mir_material_consumption.group_material_consumption_accountant"):
                rec.show_price = True
            else:
                rec.show_price = False

    @api.constrains("warehouse_id", "state")
    def _check_onhand_qty(self):
        for rec in self:
            if rec.state == "confirm":
                not_enough_qty = rec.operations.filtered(
                    lambda line: line.on_hand_qty < line.product_uom_qty and line.type == 'add'
                )

                if not_enough_qty:
                    raise ValidationError(
                        _(
                            f"Not enough on hand quantity! \nProducts:{not_enough_qty.mapped('product_id.display_name')}"
                        )
                    )

    @api.onchange("equipment_type_id")
    def _compute_is_equipment(self):
        vehicle_type = self.env.ref("mir_material_consumption.fleet_vehicle").id

        for rec in self:
            rec.is_equipment = vehicle_type != rec.equipment_type_id.id

    @api.onchange("equipment_type_id", "vehicle_id", "equipment_id")
    def _onchange_equipment_type_id(self):
        for rec in self:
            if rec.is_equipment:
                rec.ref_entity_id = rec.equipment_id or False
            else:
                rec.ref_entity_id = rec.vehicle_id or False
                rec.driver_id = rec.vehicle_id.driver_id if rec.vehicle_id else False

    @api.onchange("ref_entity_id")
    def _onchange_entity_id(self):
        if self.ref_entity_id:
            self.location_dest_id = (
                self.ref_entity_id.consumption_location_id

                if self.consumption_type == "fuel"
                else self.ref_entity_id.maintenance_location_id
            )
            self.account_id = (
                self.ref_entity_id.consumption_account_id

                if self.consumption_type == "fuel"
                else self.ref_entity_id.maintenance_account_id
            )
            # self.journal_id = self.ref_entity_id.journal_id
        else:
            self.location_dest_id = None
            # self.journal_id = None

    @api.onchange("company_id")
    def _default_warehouse_id(self):
        warehouse = self.env["stock.warehouse"]
        warehouse |= self.env.user.property_warehouse_id

        warehouse = warehouse.filtered(lambda w: w.company_id == self.company_id)

        if not warehouse:
            warehouse |= self.env.user.warehouse_ids
            warehouse = warehouse.filtered(lambda w: w.company_id == self.company_id)

        self.warehouse_id = warehouse[0] if warehouse else False

    @api.onchange("warehouse_id", "location_src_id")
    def _onchange_warehouse_id(self):
        self.operations._onchange_warehouse_id()

    @api.depends(
        "operations.price_subtotal",
        "fees_lines.price_subtotal",
        "pricelist_id.currency_id",
    )
    def _amount_untaxed(self):
        for order in self:
            total = sum(operation.price_subtotal for operation in order.operations)
            total += sum(fee.price_subtotal for fee in order.fees_lines)
            currency = order.pricelist_id.currency_id or self.env.company.currency_id
            order.amount_untaxed = currency.round(total)

    @api.depends(
        "operations.price_unit",
        "operations.product_uom_qty",
        "operations.product_id",
        "fees_lines.price_unit",
        "fees_lines.product_uom_qty",
        "fees_lines.product_id",
        "pricelist_id.currency_id",
        "driver_id",
    )
    def _amount_tax(self):
        for order in self:
            val = 0.0
            currency = order.pricelist_id.currency_id or self.env.company.currency_id

            for operation in order.operations:
                if operation.tax_id:
                    tax_calculate = operation.tax_id.compute_all(
                        operation.price_unit,
                        currency,
                        operation.product_uom_qty,
                        operation.product_id,
                        order.driver_id,
                    )

                    for c in tax_calculate["taxes"]:
                        val += c["amount"]

            for fee in order.fees_lines:
                if fee.tax_id:
                    tax_calculate = fee.tax_id.compute_all(
                        fee.price_unit,
                        currency,
                        fee.product_uom_qty,
                        fee.product_id,
                        order.driver_id,
                    )

                    for c in tax_calculate["taxes"]:
                        val += c["amount"]
            order.amount_tax = val

    @api.depends("amount_untaxed", "amount_tax")
    def _amount_total(self):
        for order in self:
            currency = order.pricelist_id.currency_id or self.env.company.currency_id
            order.amount_total = currency.round(order.amount_untaxed + order.amount_tax)

    @api.onchange("driver_id")
    def onchange_driver_id(self):
        self = self.with_company(self.company_id)

        if not self.driver_id:
            self.pricelist_id = self.env["product.pricelist"].search(
                [
                    ("company_id", "in", [self.env.company.id, False]),
                ],
                limit=1,
            )
        else:
            self.pricelist_id = self.driver_id.property_product_pricelist.id

    def button_dummy(self):
        # TDE FIXME: this button is very interesting
        self.operations._compute_on_hand_qty()

        return True

    def action_view_inventory_moves(self):
        self.ensure_one()

        return {
            "name": _("Inventory Moves"),
            "type": "ir.actions.act_window",
            "target": "current",
            "view_mode": "tree,kanban,form",
            "res_model": "stock.move.line",
            "domain": [("move_id", "in", self.move_ids.ids)],
            "context": {},
        }

    def action_view_account_moves(self):
        self.ensure_one()

        return {
            "name": _("Journal Entries"),
            "type": "ir.actions.act_window",
            "target": "current",
            "view_mode": "tree,kanban,form",
            "res_model": "account.move",
            "domain": [
                "|",
                ("stock_move_id", "in", self.move_ids.ids),
                ("material_consumption_id", "=", self.id),
            ],
            "context": {},
        }

    def _check_product_tracking(self):
        invalid_lines = self.operations.filtered(
            lambda x: x.tracking != "none" and not x.lot_id
        )

        if invalid_lines:
            products = invalid_lines.product_id
            raise ValidationError(
                _(
                    "Serial number is required for operation lines with products: %s",
                    ", ".join(products.mapped("display_name")),
                )
            )

    def action_confirm(self):
        self.ensure_one()

        if self.filtered(lambda rec: rec.state != "draft"):
            raise UserError(_("Only draft material consumption can be confirmed."))

        if self.operations.filtered(lambda line: line.product_uom_qty < 0):
            raise UserError(_("You can not enter negative quantities."))

        self.operations._compute_on_hand_qty()
        self._check_company()
        self.operations._check_company()
        self.fees_lines._check_company()
        self._check_product_tracking()

        self._action_material_consumption()

        return True

    def _action_material_consumption(self):
        """Creates stock move for operation for consumption order."""
        StockMove = self.env["stock.move"]

        for rec in self:
            moves = self.env["stock.move"]

            for operation in rec.operations:
                move = StockMove.create(
                    {
                        "name": rec.name,
                        "product_id": operation.product_id.id,
                        "product_uom_qty": operation.product_uom_qty,
                        "product_uom": operation.product_uom.id,
                        # "partner_id": rec.address_id.id,
                        "location_id": operation.location_id.id,
                        "location_dest_id": operation.location_dest_id.id,
                        "material_consumption_id": rec.id,
                        "origin": rec.name,
                        "company_id": rec.company_id.id,
                    }
                )

                # Best effort to reserve the product in a (sub)-location where it is available
                product_qty = move.product_uom._compute_quantity(
                    operation.product_uom_qty,
                    move.product_id.uom_id,
                    rounding_method="HALF-UP",
                )
                available_quantity = self.env["stock.quant"]._get_available_quantity(
                    move.product_id,
                    move.location_id,
                    lot_id=operation.lot_id,
                    strict=False,
                )
                move._update_reserved_quantity(
                    product_qty,
                    available_quantity,
                    move.location_id,
                    lot_id=operation.lot_id,
                    strict=False,
                )
                # Then, set the quantity done. If the required quantity was not reserved, negative
                # quant is created in operation.location_id.
                move._set_quantity_done(operation.product_uom_qty)

                if operation.lot_id:
                    move.move_line_ids.lot_id = operation.lot_id

                moves |= move
                operation.write({"move_id": move.id, "state": "done"})

            moves._action_done()
            rec.write({"move_ids": [(4, 0, moves.ids)], "state": "confirm"})

        return True

    def action_validate(self):
        self.ensure_one()

        if self.filtered(lambda rec: rec.state != "confirm"):
            raise UserError(_("Only confirmed material consumption can be validated."))

        moves = self.sudo().env["account.move"].search(
            [
                ("stock_move_id", "in", self.mapped("operations.move_id").ids),
                ("state", "=", "posted"),
            ]
        )

        for move in moves:
            new_move = move.copy(
                {
                    "name": "/",
                    "date": fields.Date.today(),
                    "ref": move.ref,
                    "material_consumption_id": self.id,
                }
            )

            credit_acc = move.line_ids.filtered(lambda line: line.debit > 0).account_id

            for line in new_move.line_ids:
                if line.credit > 0:
                    line.write({"account_id": credit_acc.id})
                else:
                    line.write({"account_id": self.account_id.id})
            new_move.action_post()

        self.write({"state": "done", "effective_date": fields.datetime.now()})

    def batch_validate(self):
        for rec in self:
            rec.action_validate()

    def action_cancel(self):
        """Creates reverse stock move and account move (if any) for operation for consumption order."""
        StockMove = self.env["stock.move"]

        for rec in self:
            # reversal of inventory moves
            moves = self.env["stock.move"]

            for operation in rec.operations.filtered(
                lambda x: x.state == "done" and x.move_id
            ):
                move = StockMove.create(
                    {
                        "name": f"Reversal of: {rec.name}",
                        "product_id": operation.product_id.id,
                        "product_uom_qty": operation.product_uom_qty,
                        "product_uom": operation.product_uom.id,
                        # "partner_id": rec.address_id.id,
                        "location_id": operation.location_dest_id.id,
                        "location_dest_id": operation.location_id.id,
                        "material_consumption_id": rec.id,
                        "origin": rec.name,
                        "company_id": rec.company_id.id,
                    }
                )

                # Best effort to reserve the product in a (sub)-location where it is available
                product_qty = move.product_uom._compute_quantity(
                    operation.product_uom_qty,
                    move.product_id.uom_id,
                    rounding_method="HALF-UP",
                )
                available_quantity = self.env["stock.quant"]._get_available_quantity(
                    move.product_id,
                    move.location_id,
                    lot_id=operation.lot_id,
                    strict=False,
                )
                move._update_reserved_quantity(
                    product_qty,
                    available_quantity,
                    move.location_id,
                    lot_id=operation.lot_id,
                    strict=False,
                )
                # Then, set the quantity done. If the required quantity was not reserved, negative
                # quant is created in operation.location_id.
                move._set_quantity_done(operation.product_uom_qty)

                if operation.lot_id:
                    move.move_line_ids.lot_id = operation.lot_id

                moves |= move
                operation.write({"move_id": False, "state": "cancel"})

            moves._action_done()

            # reversal of journal entries (if any)

            journals = self.env["account.move"].search(
                [
                    ("material_consumption_id", "=", rec.id),
                    ("is_reversed", "=", False),
                    ("reversed_entry_id", "=", False),
                    ("state", "=", "posted"),
                ]
            )

            for journal in journals:
                default_vals = {
                    "ref": f"Reversal of: {journal.name}",
                }
                new_journal = journal._reverse_moves([default_vals])
                new_journal.action_post()
                journal.write({"is_reversed": True})

            rec.write({"move_ids": [(4, 0, moves.ids)], "state": "cancel"})

        return True

    def action_reset(self):
        if self.filtered(lambda rec: rec.state != "cancel"):
            raise UserError(
                _(
                    "Material Consumption Order must be canceled in order to reset it to draft."
                )
            )
        self.mapped("operations").write({"state": "draft"})

        return self.write({"state": "draft"})

    @api.ondelete(at_uninstall=False)
    def _unlink_except_confirmed(self):
        for order in self:
            if order.state == "done":
                raise UserError(
                    _("You cannot delete a completed material consumption order.")
                )

            if order.state not in ("draft", "cancel"):
                raise UserError(
                    _(
                        "You can not delete a material consumption order once it has been confirmed. You must first cancel it."
                    )
                )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            consumption_type = vals.get("consumption_type", "fuel")
            vals["name"] = self.env["ir.sequence"].next_by_code(
                f"{consumption_type}_consumption_name"
            ) or _("New")

        return super().create(vals_list)


class ConsumptionTags(models.Model):
    """Tags of Consumption's tasks"""

    _name = "consumption.tags"
    _description = "Consumption Tags"

    def _get_default_color(self):
        return randint(1, 11)

    name = fields.Char("Tag Name", required=True)
    color = fields.Integer(string="Color Index", default=_get_default_color)

    _sql_constraints = [
        ("name_uniq", "unique (name)", "Tag name already exists!"),
    ]
