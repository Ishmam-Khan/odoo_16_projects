from odoo import api, fields, models, _
from datetime import datetime, date, timedelta
import pytz
from odoo.tools.float_utils import float_round


class InventoryWizard(models.TransientModel):
    _name = "inventory.wizard"
    _description = "Inventory Wizard"

    def _get_from_date(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1)

    from_date = fields.Date(string="Date From", default=_get_from_date, required=True)
    to_date = fields.Date(string="Date To", default=fields.Date.context_today, required=True)
    product_ids = fields.Many2many("product.product", string="Product", required=True)
    warehouse_id = fields.Many2one("stock.warehouse", string="Warehouse")
    company_id = fields.Many2one("res.company", string="Company", required=True, default=lambda self: self.env.company)
    active_all_warehouses = fields.Boolean(string="All Warehouses", default=True)

    def _compute_quantities_dict(self, product, lot_id, owner_id, package_id, from_date=False, to_date=False):
        warehouse_ids = self.env['stock.warehouse'].search([]) if self.active_all_warehouses else self.warehouse_id
        domain_quant_loc, domain_move_in_loc, domain_move_out_loc = self.with_context(warehouse_id=warehouse_ids).env['product.product']._get_domain_locations()
        domain_quant = [('product_id', 'in', self.product_ids.ids)] + domain_quant_loc
        dates_in_the_past = False
        # only to_date as to_date will correspond to qty_available
        to_date = fields.Datetime.to_datetime(to_date) - timedelta(hours=6)
        if to_date and to_date < fields.Datetime.now():
            dates_in_the_past = True

        domain_move_in = [('product_id', 'in', product.ids)] + domain_move_in_loc
        domain_move_out = [('product_id', 'in', product.ids)] + domain_move_out_loc
        if lot_id is not None:
            domain_quant += [('lot_id', '=', lot_id)]
        if owner_id is not None:
            domain_quant += [('owner_id', '=', owner_id)]
            domain_move_in += [('restrict_partner_id', '=', owner_id)]
            domain_move_out += [('restrict_partner_id', '=', owner_id)]
        if package_id is not None:
            domain_quant += [('package_id', '=', package_id)]
        if dates_in_the_past:
            domain_move_in_done = list(domain_move_in)
            domain_move_out_done = list(domain_move_out)
        if from_date:
            date_date_expected_domain_from = [('date', '>=', from_date)]
            domain_move_in += date_date_expected_domain_from
            domain_move_out += date_date_expected_domain_from
        if to_date:
            date_date_expected_domain_to = [('date', '<=', to_date)]
            domain_move_in += date_date_expected_domain_to
            domain_move_out += date_date_expected_domain_to

        Move = self.env['stock.move.line'].with_context(active_test=False)
        Quant = self.env['stock.quant'].with_context(active_test=False)

        quants_res = dict((item['product_id'][0], (item['quantity'], item['reserved_quantity'])) for item in Quant._read_group(domain_quant, ['product_id', 'quantity', 'reserved_quantity'], ['product_id'], orderby='id'))
        if dates_in_the_past:
            # Calculate the moves that were done before now to calculate back in time (as most questions will be recent ones)
            domain_move_in_done = [('state', '=', 'done'), ('date', '>', to_date)] + domain_move_in_done
            domain_move_out_done = [('state', '=', 'done'), ('date', '>', to_date)] + domain_move_out_done
            move_in_res_past_uom_wise = Move._read_group(domain_move_in_done, ['product_id', 'qty_done'], ['product_uom_id'], orderby='id')
            moves_in_res_past = 0
            for uom_wise_internal in move_in_res_past_uom_wise:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_internal['product_uom_id'][0])])
                moves_in_res_past += target_uom._compute_quantity(uom_wise_internal['qty_done'],
                                                                              product.uom_id,
                                                                              rounding_method='HALF-UP')

            moves_out_res_past_uom_wise = Move._read_group(domain_move_out_done, ['product_id', 'qty_done'], ['product_uom_id'], orderby='id')
            moves_out_res_past = 0
            for uom_wise_internal in moves_out_res_past_uom_wise:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_internal['product_uom_id'][0])])
                moves_out_res_past += target_uom._compute_quantity(uom_wise_internal['qty_done'],
                                                                              product.uom_id,
                                                                              rounding_method='HALF-UP')
            # moves_in_res_past = dict((item['product_id'][0], item['qty_done']) for item in Move._read_group(domain_move_in_done, ['product_id', 'qty_done'], ['product_uom_id'], orderby='id'))
            # moves_out_res_past = dict((item['product_id'][0], item['qty_done']) for item in Move._read_group(domain_move_out_done, ['product_id', 'qty_done'], ['product_uom_id'], orderby='id'))

        res = dict()
        for product in self.product_ids.with_context(prefetch_fields=False):
            origin_product_id = product._origin.id
            product_id = product.id
            if not origin_product_id:
                res[product_id] = dict.fromkeys(
                    ['qty_available', 'free_qty', 'incoming_qty', 'outgoing_qty', 'virtual_available'],
                    0.0,
                )
                continue
            rounding = product.uom_id.rounding
            res[product_id] = {}
            if dates_in_the_past:
                qty_available = quants_res.get(origin_product_id, [0.0])[0] - moves_in_res_past + moves_out_res_past
            else:
                qty_available = quants_res.get(origin_product_id, [0.0])[0]
            res[product_id]['qty_available'] = float_round(qty_available, precision_rounding=rounding)

        return res

    def get_detailed_report_data(self):
        product_transaction_list = []
        date_from = datetime.combine(self.from_date, datetime.min.time()) - timedelta(hours=6)
        date_to = datetime.combine(self.to_date, datetime.max.time()) - timedelta(hours=6)

        warehouse_ids = (
            [warehouse.id for warehouse in self.env['stock.warehouse'].search([])]
            if self.active_all_warehouses
            else [self.warehouse_id.id]
        )

        location_ids = self.env['stock.location'].search([('warehouse_id', 'in', warehouse_ids)])

        for product in self.product_ids:
            # opening_qty = self.with_context({"to_date": date_from}, warehouse=warehouse_ids)._compute_quantities_dict(product, self._context.get('lot_id'), self._context.get('owner_id'), self._context.get('package_id'), self._context.get('from_date'), self.from_date).get(product.id, {}).get('qty_available', 0.0)
            opening_qty = 0.0
            for warehouse in warehouse_ids:
                warehouse_qty = self.with_context(
                    {"to_date": date_from, "warehouse": warehouse})._compute_quantities_dict(product, self._context.get(
                    'lot_id'), self._context.get('owner_id'), self._context.get('package_id'), self._context.get(
                    'from_date'), self.from_date).get(product.id, {}).get('qty_available', 0.0)
                opening_qty += warehouse_qty

            product_dict = {
                "product_id": product.id,
                "product_code": product.default_code,
                "product_name": product.display_name,
                "uom_name": product.uom_id.name,
                "opening_stock": opening_qty,
                "inward": 0,
                "incoming_trans_qty": 0,
                "incoming_loan": 0,
                "outgoing_loan": 0,
                "inward_total": 0,
                "outward": 0,
                "outgoing_trans_qty": 0,
                "outward_total": 0,
                "wastage": 0,
                "total": 0,
                "adjustment": 0,
                "closing_stock": 0,
            }

            inward_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                             ('location_dest_id', 'in', location_ids.ids), ('state', '=', 'done'),
                             ('location_id.usage', 'in', ('supplier', 'production', 'customer'))]
            field_list = ['product_id', 'product_uom_id', 'qty_done']

            inward_moves = self.env['stock.move.line'].read_group(inward_domain, field_list, groupby=['product_uom_id'], lazy=False)

            inward_qty = 0.0
            for uom_wise_inward in inward_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_inward['product_uom_id'][0])])
                inward_qty += target_uom._compute_quantity(uom_wise_inward['qty_done'], product.uom_id, rounding_method='HALF-UP')

            internal_in_domain = [('product_id', '=', product.id), ('date', '>=', date_from),
                                  ('date', '<=', date_to), ('location_id.usage', '!=', 'inventory'),
                                  ('location_dest_id', 'in', location_ids.ids), ('state', '=', 'done'),
                                  ('picking_type_id.code', '=', 'internal')]
            internal_incoming_moves = self.env["stock.move.line"].read_group(internal_in_domain, field_list, groupby=['product_uom_id'], lazy=False)

            internal_incoming_moves_total = 0.0
            for uom_wise_internal in internal_incoming_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_internal['product_uom_id'][0])])
                internal_incoming_moves_total += target_uom._compute_quantity(uom_wise_internal['qty_done'],
                                                                              product.uom_id,
                                                                              rounding_method='HALF-UP')

            incoming_loan_domain = [('product_id', '=', product.id), ('date', '>=', date_from),
                                    ('date', '<=', date_to), ('location_id.is_loan_location', '=', True),
                                    ('location_dest_id', 'in', location_ids.ids), ('state', '=', 'done')]

            incoming_loan_moves = self.env["stock.move.line"].read_group(incoming_loan_domain, field_list, groupby=['product_uom_id'], lazy=False)
            incoming_loan_total = 0.0
            for uom_wise_loan in incoming_loan_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_loan['product_uom_id'][0])])
                incoming_loan_total += target_uom._compute_quantity(uom_wise_loan['qty_done'], product.uom_id, rounding_method='HALF-UP')

            inward_total = inward_qty + internal_incoming_moves_total + incoming_loan_total

            outward_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                              ('location_id', 'in', location_ids.ids), ('location_dest_id.usage', 'in', ('customer', 'supplier')),
                              ('state', '=', 'done')]
            outward_moves = self.env["stock.move.line"].read_group(outward_domain, field_list, groupby=['product_uom_id'],
                                                              lazy=False)

            sales_qty = 0.0
            for uom_wise_outward in outward_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_outward['product_uom_id'][0])])
                sales_qty += target_uom._compute_quantity(uom_wise_outward['qty_done'], product.uom_id,
                                                          rounding_method='HALF-UP')

            consumption_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                                  ('location_id', 'in', location_ids.ids), ('state', '=', 'done'),
                                  ('location_dest_id.usage', '=', 'production')]

            consumption_moves = self.env["stock.move.line"].read_group(consumption_domain, field_list,
                                                                  groupby=['product_uom_id'], lazy=False)

            consumption_qty = 0.0
            for uom_wise_consumption in consumption_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_consumption['product_uom_id'][0])])
                consumption_qty += target_uom._compute_quantity(uom_wise_consumption['qty_done'], product.uom_id,
                                                                rounding_method='HALF-UP')

            outward_qty = sales_qty + consumption_qty

            internal_outgoing_domain = [('product_id', '=', product.id), ('date', '>=', date_from),
                                        ('date', '<=', date_to), ('location_id', 'in', location_ids.ids),
                                        ('location_dest_id.usage', '!=', 'inventory'), ('state', '=', 'done'),
                                        ('picking_type_id.code', '=', 'internal')]

            internal_outgoing_moves = self.env["stock.move.line"].read_group(internal_outgoing_domain, field_list,
                                                                        groupby=['product_uom_id'], lazy=False)

            internal_outgoing_moves_total = 0.0
            for uom_wise_internal in internal_outgoing_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_internal['product_uom_id'][0])])
                internal_outgoing_moves_total += target_uom._compute_quantity(
                    uom_wise_internal['qty_done'], product.uom_id, rounding_method='HALF-UP'
                )

            wastage_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                              ('location_id', 'in', location_ids.ids), ('location_dest_id.scrap_location', '=', True),
                              ('state', '=', 'done')]
            wastage = self.env["stock.move.line"].read_group(wastage_domain, field_list, groupby=['product_uom_id'], lazy=False)

            wastage_total = 0.0
            for uom_wise_wastage in wastage:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_wastage['product_uom_id'][0])])
                wastage_total += target_uom._compute_quantity(uom_wise_wastage['qty_done'], product.uom_id,
                                                              rounding_method='HALF-UP')

            wastage_in_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                                 ('location_id.scrap_location', '=', True), ('state', '=', 'done'),
                                 ('location_dest_id', 'in', location_ids.ids)]

            wastage_in_moves = self.env["stock.move.line"].read_group(wastage_in_domain, field_list, groupby=['product_uom_id'],
                                                                 lazy=False)

            wastage_in_total = 0.0
            for uom_wise_wastage_in in wastage_in_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_wastage_in['product_uom_id'][0])])
                wastage_in_total += target_uom._compute_quantity(uom_wise_wastage_in['qty_done'], product.uom_id,
                                                                 rounding_method='HALF-UP')

            wastage_subtotal = wastage_total - wastage_in_total

            outgoing_loan_domain = [('product_id', '=', product.id), ('date', '>=', date_from),
                                    ('date', '<=', date_to), ('location_id', 'in', location_ids.ids),
                                    ('location_dest_id.is_loan_location', '=', True), ('state', '=', 'done')]

            outgoing_loan_moves = self.env["stock.move.line"].read_group(outgoing_loan_domain, field_list, groupby=['product_uom_id'], lazy=False)

            outgoing_loan_total = 0.0
            for uom_wise_outgoing_loan in outgoing_loan_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_outgoing_loan['product_uom_id'][0])])
                outgoing_loan_total += target_uom._compute_quantity(uom_wise_outgoing_loan['qty_done'], product.uom_id,
                                                                    rounding_method='HALF-UP')

            outward_total = outward_qty + internal_outgoing_moves_total + wastage_subtotal + outgoing_loan_total

            adjustment_in_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                                    ('location_dest_id', 'in', location_ids.ids), ('state', '=', 'done'),
                                    ('location_id.usage', '=', 'inventory'), ('location_id.scrap_location', '=', False),
                                    ('location_id.is_loan_location', '=', False)]
            adjustment_in_moves = self.env["stock.move.line"].read_group(adjustment_in_domain, field_list,
                                                                    groupby=['product_uom_id'],
                                                                    lazy=False)
            adjustment_in_total = 0.0
            for uom_wise_adjustment in adjustment_in_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_adjustment['product_uom_id'][0])])
                adjustment_in_total += target_uom._compute_quantity(uom_wise_adjustment['qty_done'],
                                                                    product.uom_id,
                                                                    rounding_method='HALF-UP')

            adjustment_out_domain = [('product_id', '=', product.id), ('date', '>=', date_from),
                                     ('date', '<=', date_to), ('state', '=', 'done'),
                                     ('location_id', 'in', location_ids.ids),
                                     ('location_dest_id.usage', '=', 'inventory'), ('location_dest_id.scrap_location', '=', False),
                                     ('location_dest_id.is_loan_location', '=', False)]
            adjustment_out_moves = self.env["stock.move.line"].read_group(adjustment_out_domain, field_list,
                                                                     groupby=['product_uom_id'],
                                                                     lazy=False)

            adjustment_out_total = 0.0
            for uom_wise_adjustment in adjustment_out_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_adjustment['product_uom_id'][0])])
                adjustment_out_total -= target_uom._compute_quantity(uom_wise_adjustment['qty_done'],
                                                                     product.uom_id,
                                                                     rounding_method='HALF-UP')

            adjustment_moves_total = adjustment_in_total + adjustment_out_total

            closing_total = opening_qty + inward_total - outward_total + adjustment_moves_total

            product_dict["inward"] = inward_qty
            product_dict["incoming_trans_qty"] = internal_incoming_moves_total
            product_dict["incoming_loan"] = incoming_loan_total
            product_dict["inward_total"] = inward_total
            product_dict["outward"] = outward_qty
            product_dict["outgoing_trans_qty"] = internal_outgoing_moves_total
            product_dict["outgoing_loan"] = outgoing_loan_total
            product_dict["wastage"] = wastage_subtotal
            product_dict["outward_total"] = outward_total
            product_dict["adjustment"] = adjustment_moves_total
            product_dict["closing_stock"] = closing_total

            product_transaction_list.append(product_dict)

        return product_transaction_list

    def preview_pdf(self, report_type: str = "qweb-html"):
        report = self.env.ref("mir_stock.action_mir_inventory_report")
        report.sudo().write({"report_type": report_type})

        return report.report_action(self)

    def print_pdf(self):
        report = self.env.ref("mir_stock.action_mir_inventory_report")
        report.sudo().write({"report_type": "qweb-pdf"})

        return report.report_action(self)
