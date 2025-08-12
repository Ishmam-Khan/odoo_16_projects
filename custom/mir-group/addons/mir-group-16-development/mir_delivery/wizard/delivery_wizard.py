from odoo import api, fields, models, _
from datetime import datetime, date, timedelta
import pytz
from odoo.tools.float_utils import float_round


class DeliveryWizard(models.TransientModel):
    _name = 'delivery.wizard'
    _description = 'Delivery Report Wizard'

    def _get_from_date(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1)

    from_date = fields.Date(string="Date From", default=_get_from_date, required=True)
    to_date = fields.Date(string="Date To", default=fields.Date.context_today, required=True)
    product_ids = fields.Many2many("product.product", string="Product", required=True)
    warehouse_id = fields.Many2one("stock.warehouse", string="Warehouse")
    company_id = fields.Many2one("res.company", string="Company", required=True, default=lambda self: self.env.company)
    active_all_warehouses = fields.Boolean(string="All Warehouses", default=True)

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
            product_dict = {
                "product_id": product.id,
                "product_name": product.display_name,
                "uom_name": product.uom_id.name,
                "delivery_qty": 0,
                "transit_qty": 0,
                "return_qty": 0,
                "actual_delivery_qty": 0
            }

            outward_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                              ('location_id', 'in', location_ids.ids),
                              ('location_dest_id.usage', '=', 'customer'),
                              ('state', '=', 'done')]

            field_list = ['product_id', 'product_uom_id', 'qty_done', 'reserved_qty']

            outward_moves = self.env["stock.move.line"].read_group(outward_domain, field_list,
                                                                   groupby=['product_uom_id'],
                                                                   lazy=False)

            delivered_qty = 0.0
            for uom_wise_outward in outward_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_outward['product_uom_id'][0])])
                delivered_qty += target_uom._compute_quantity(uom_wise_outward['qty_done'], product.uom_id,
                                                              rounding_method='HALF-UP')

            return_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                             ('location_dest_id', 'in', location_ids.ids), ('state', '=', 'done'), ('location_id.usage',
                                                                                                    '=', 'customer')]

            return_moves = self.env["stock.move.line"].read_group(return_domain, field_list,
                                                                  groupby=['product_uom_id'], lazy=False)

            return_qty = 0.0
            for uom_wise_return in return_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_return['product_uom_id'][0])])
                return_qty += target_uom._compute_quantity(uom_wise_return['qty_done'], product.uom_id,
                                                           rounding_method='HALF-UP')

            transit_domain = [('product_id', '=', product.id), ('date', '>=', date_from), ('date', '<=', date_to),
                              ('location_id', 'in', location_ids.ids),
                              ('location_dest_id.usage', '=', 'customer'), ('picking_id.state', '=', 'dm_approved')]

            transit_moves = self.env["stock.move.line"].read_group(transit_domain, field_list,
                                                                   groupby=['product_uom_id'], lazy=False)

            transit_qty = 0.0
            for uom_wise_transit in transit_moves:
                target_uom = self.env['uom.uom'].search([('id', '=', uom_wise_transit['product_uom_id'][0])])
                transit_qty += target_uom._compute_quantity(uom_wise_transit['reserved_qty'], product.uom_id,
                                                           rounding_method='HALF-UP')

            product_dict['return_qty'] = return_qty
            product_dict['delivery_qty'] = delivered_qty
            product_dict['transit_qty'] = transit_qty
            product_dict['actual_delivery_qty'] = delivered_qty + transit_qty - return_qty

            product_transaction_list.append(product_dict)

        return product_transaction_list

    def preview_pdf(self, report_type: str = "qweb-html"):
        report = self.env.ref("mir_delivery.action_mir_delivery_report")
        report.sudo().write({"report_type": report_type})

        return report.report_action(self)

    def print_pdf(self):
        report = self.env.ref("mir_delivery.action_mir_delivery_report")
        report.sudo().write({"report_type": "qweb-pdf"})

        return report.report_action(self)
