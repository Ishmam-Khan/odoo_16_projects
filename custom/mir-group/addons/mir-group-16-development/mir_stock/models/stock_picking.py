from odoo import _, fields, models, api
from odoo.exceptions import UserError, AccessError
from odoo.tools.float_utils import float_compare
from datetime import datetime, timedelta


class StockPicking(models.Model):
    _inherit = "stock.picking"

    product_type = fields.Selection(related="sale_id.product_type")
    transport_mode = fields.Selection(related="sale_id.transport_mode", store=True)
    pumping_status = fields.Selection(selection=[
            ("with", "With Pump"),
            ("non", "Non Pump"),
        ], string='Pumping Status')
    do_id = fields.Char(related="sale_id.so_reference", string="D.O. No.")

    challan_number = fields.Char(string="Challan Number", states={"done": [("readonly", True)]})
    gate_entry_num = fields.Char(string="Gate Entry Number",
                                 invisible=lambda s: s.picking_type_code not in ('incoming', 'internal'),
                                 states={"done": [("readonly", True)]})
    in_entry_num = fields.Char(string="In Entry Number",
                               invisible=lambda s: s.picking_type_code not in ('incoming', 'internal'),
                               states={"done": [("readonly", True)]})
    qc_note = fields.Text(string="QC Note", invisible=lambda s: s.picking_type_code not in ('incoming', 'internal'),
                          states={"done": [("readonly", True)]})
    done_qty = fields.Float(string="Done Quantity", compute="_compute_done_qty", store=True)

    state = fields.Selection(
        selection_add=[("sm_confirm", "SM Confirm"), ("qc_approved", "QC Approved"), ('src_confirm', 'Source Confirm'),
                       ('dst_confirm', 'Destination Confirm'), ("dm_approved", "DM Approved"),
                       ("done",)])
    qc_user_id = fields.Many2one("res.users", states={"done": [("readonly", True)]})
    qc_user_access = fields.Boolean(compute="_compute_qc_user_access", invisible=True)

    is_src_button_invisible = fields.Boolean(readonly=True, compute="_compute_is_src_button_invisible")
    is_dst_button_invisible = fields.Boolean(readonly=True, compute="_compute_is_dst_button_invisible")

    display_validate = fields.Boolean(compute="_compute_display_validate", string="Display Validate")

    customer_delivery_id = fields.Many2one('customer.delivery', string='Customer Delivery Address',
                                           states={"done": [("readonly", True)]})
    src_location_usage = fields.Selection(related='location_id.usage')
    dest_location_usage = fields.Selection(related='location_dest_id.usage')
    trip_no = fields.Char(string="Trip No")
    real_quantity = fields.Float(string="Real Quantity", states={"done": [("readonly", True)]})
    source_confirm_date = fields.Datetime(string="Source Confirm Time", default=datetime.now(), store=True)
    custom_requisition_id = fields.Many2one('requisition.master', 'Requisition', copy=False)

    def button_validate(self):
        res = super(StockPicking, self).button_validate()
        for picking in self:
            picking_company = picking.company_id.id
            selected_company = self.env.company.id
            if selected_company != picking_company:
                raise UserError(_(f"You cannot validate the transfer from another company. This transfer was generated from {picking.company_id.name}!"))

        return res

    @api.depends("picking_type_id.code")
    def _compute_display_validate(self):
        for picking in self:
            if picking.picking_type_id.code == 'incoming' and self.env.user.has_group(
                    "mir_stock.group_receipt_validation_manager"):
                picking.display_validate = True
            elif picking.picking_type_id.code == 'outgoing' and self.env.user.has_group(
                    "mir_stock.group_delivery_validation_manager"):
                picking.display_validate = True
            elif picking.picking_type_id.code == 'internal' and self.env.user.has_group(
                    "mir_stock.group_transfer_validation_manager"):
                picking.display_validate = True
            else:
                picking.display_validate = False

    @api.depends("state")
    def _compute_done_qty(self):
        for rec in self:
            if rec.state == "done":
                rec.done_qty = sum(rec.move_ids_without_package.mapped("quantity_done"))
            else:
                rec.done_qty = 0

    def split_picking(self):
        """This method is called when the user chose to create a backorder. It will create a new
        picking, the backorder, and move the stock.moves that are not `done` or `cancel` into it.
        """

        for picking in self:
            # Check the picking state and condition before split

            if picking.state == "draft":
                raise UserError(_("Mark as todo this picking please."))

            if all([x.qty_done == 0.0 for x in picking.move_line_ids]):
                raise UserError(
                    _(
                        "You must enter done quantity in order to split your "
                        "picking in several ones."
                    )
                )

            # Split moves considering the qty_done on moves
            backorder_moves_vals = []
            zero_quantity_moves = self.move_ids.filtered(lambda m: m.quantity_done == 0)

            is_reserved = not picking.show_check_availability

            if is_reserved:
                picking.sudo().do_unreserve()

            for move in picking.move_ids_without_package:
                # rounding = move.product_uom.rounding
                rounding = self.env["decimal.precision"].precision_get(
                    "Product Unit of Measure"
                )

                if (
                        float_compare(
                            move.quantity_done,
                            move.product_uom_qty,
                            precision_digits=rounding,
                        )
                        < 0
                ):
                    # Need to do some kind of conversion here
                    qty_split = move.product_uom._compute_quantity(
                        move.product_uom_qty - move.quantity_done,
                        move.product_id.uom_id,
                        rounding_method="HALF-UP",
                    )
                    new_move_vals = move._split(qty_split)
                    backorder_moves_vals += new_move_vals

            if not backorder_moves_vals and not zero_quantity_moves:
                raise UserError(_("No moves to split."))

            backorder_moves = self.env["stock.move"].create(backorder_moves_vals)

            backorder_moves += zero_quantity_moves

            # If we have new moves to move, create the backorder picking
            if backorder_moves:
                backorder_picking = picking.sudo().copy(
                    {
                        "name": "/",
                        "move_ids": [],
                        "move_line_ids": [],
                        "backorder_id": picking.id,
                        "custom_requisition_id": picking.custom_requisition_id.id,
                        "pumping_status": picking.pumping_status,
                    }
                )
                picking.sudo().message_post(
                    body=_(
                        "The backorder %s has been created.",
                        backorder_picking._get_html_link(),
                    )
                )
                backorder_moves.write({"picking_id": backorder_picking.id})
                backorder_moves.move_line_ids.package_level_id.write(
                    {"picking_id": backorder_picking.id}
                )
                backorder_moves.mapped("move_line_ids").write(
                    {"picking_id": backorder_picking.id}
                )
                # TODO: conditional force assign
                # if self.env.user.company_id.id == 5:
                #     for move in new_moves:
                #         if move.picking_id and move.picking_id.picking_type_id.code == 'outgoing':
                #             move.picking_id.force_assign()
                # else:
                backorder_moves._action_assign()

            if is_reserved:
                picking.sudo().action_assign()

    def print_mrr(self):
        self.message_post(body=_(f"MRR Printed by {self.env.user.name}"))

        return self.env.ref('mir_stock.action_print_mrr').report_action(self)

    def name_get(self):
        res = [
            (
                rec.id,
                f"{rec.name} - {rec.date_done or ''} ({rec.done_qty} units)"

                if rec.state == "done" and rec.done_qty
                else rec.name,
            )

            for rec in self
        ]

        return res

    def confirm_sm(self):
        for rec in self:
            if rec.state == 'assigned':
                rec.state = 'sm_confirm'
                if all(q.quality_state == 'pass' for q in rec.check_ids):
                    rec.state = 'qc_approved'

    def _compute_qc_user_access(self):
        for rec in self:
            rec.qc_user_access = (not rec.qc_user_id) or rec.qc_user_id.id == self.env.uid

    def _compute_is_src_button_invisible(self):
        # For Source button access
        # Never depends on this field for further use
        for rec in self:
            rec.is_src_button_invisible = False
            if not rec.is_src_button_invisible:
                try:
                    self.location_id.check_access_rule('read')

                except AccessError as e:
                    rec.is_src_button_invisible = True
                except Exception as e:
                    pass

    def _compute_is_dst_button_invisible(self):
        # For Destination button access
        # Never depends on this field for further use
        for rec in self:
            rec.is_dst_button_invisible = False
            if not rec.is_dst_button_invisible:
                try:
                    self.location_dest_id.check_access_rule('read')

                except AccessError as e:
                    rec.is_dst_button_invisible = True
                except Exception as e:
                    pass

    def confirm_source(self):
        for rec in self:
            if rec.state == 'assigned':
                rec.state = 'src_confirm'

        self.source_confirm_date = fields.datetime.now()
        source_confirm_date = self.source_confirm_date

        self.write({
            'source_confirm_date': source_confirm_date
        })

    def confirm_destination(self):
        for rec in self:
            if rec.state == 'src_confirm':
                rec.state = 'dst_confirm'

    def approve_dm(self):
        for rec in self:
            if rec.state == 'assigned':
                rec.state = 'dm_approved'

    def check_quality(self):
        res = super().check_quality()
        checkable_products = self.mapped('move_line_ids').mapped('product_id')
        checks = self.check_ids.filtered(
            lambda check: check.quality_state == 'none' or check.quality_state == 'fail' and (
                    check.product_id in checkable_products or check.measure_on == 'operation'))
        if checks:
            return checks.action_open_quality_check_wizard()
        return res

    @api.onchange('location_id', 'location_dest_id')
    def _onchange_locations(self):
        res = super()._onchange_locations()

        (self.move_line_ids | self.move_line_ids_without_package).update({
            "location_id": self.location_id,
            "location_dest_id": self.location_dest_id
        })

        return res


# class StockMove(models.Model):
#     _inherit = "stock.move"
#
#     alternate_product = fields.Char(string="Alternate Product")


class QualityCheckWizard(models.TransientModel):
    _inherit = 'quality.check.wizard'

    stock_picking_id = fields.Many2one('stock.picking')

    def do_pass(self):
        res = super().do_pass()
        failed_records = self.check_ids.filtered(lambda s: s.quality_state == 'fail' or s.quality_state == 'none')
        if not failed_records:
            self.current_check_id.picking_id.write({
                'state': 'qc_approved',
                'qc_note': self.additional_note,
            })
        return res

    def do_fail(self):
        res = super().do_fail()
        self.current_check_id.picking_id.write({
            'qc_note': self.additional_note,
        })
        return res


class InheritQualityCheck(models.Model):
    _inherit = 'quality.check'

    def do_pass(self):
        res = super().do_pass()
        failed_records = self.picking_id.check_ids.filtered(
            lambda s: s.quality_state == 'fail' or s.quality_state == 'none')
        if not failed_records:
            self.picking_id.write({
                'state': 'qc_approved',
                'qc_note': self.additional_note,
            })
        return res

    def do_fail(self):
        res = super().do_fail()
        self.picking_id.write({
            'state': 'sm_confirm',
            'qc_note': self.additional_note,
        })
        return res
