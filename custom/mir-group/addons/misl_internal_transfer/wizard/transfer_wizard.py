from odoo import models, fields, api
from datetime import datetime, timedelta


class TransferWizard(models.TransientModel):
    _name = 'transfer.wizard'
    _description = 'Transfer Report Wizard'

    def _get_from_date(self):
        today = fields.Date.context_today(self)
        return today.replace(day=1)

    from_date = fields.Date(string="Date From", default=_get_from_date, required=True)
    to_date = fields.Date(string="Date To", default=fields.Date.context_today, required=True)
    product_ids = fields.Many2many("product.product", string="Product", required=True)
    warehouse_id = fields.Many2one("stock.warehouse", string="Warehouse", required=True)
    destination_warehouse_id = fields.Many2one("stock.warehouse", string="Destination Warehouse")
    active_destination_whs = fields.Boolean(string="All Destination Warehouses", default=True)

    # destination_ids = fields.Many2many(
    #     "stock.location",
    #     string="Destination Locations",
    #     default=lambda self: self._default_destinations(),
    # )

    # @api.model
    # def _default_destinations(self):
    #     """Select all warehouses by default."""
    #     return self.env["stock.location"].search([('usage', '=', 'internal')])

    company_id = fields.Many2one("res.company", string="Company", required=True, default=lambda self: self.env.company)

    def get_detailed_report_data(self):
        product_transaction_list = []
        date_from = datetime.combine(self.from_date, datetime.min.time()) - timedelta(hours=6)
        date_to = datetime.combine(self.to_date, datetime.max.time()) - timedelta(hours=6)

        location_ids = self.env['stock.location'].search([('warehouse_id', '=', self.warehouse_id.id)])

        dest_warehouse_ids = (
            [warehouse.id for warehouse in self.env['stock.warehouse'].search([('id', '!=', self.warehouse_id.id)])]
            if self.active_destination_whs
            else [self.destination_warehouse_id.id]
        )

        dest_location_ids = self.env['stock.location'].search([('warehouse_id', 'in', dest_warehouse_ids)])

        for product in self.product_ids:
            product_dict = {
                "product_id": product.id,
                "product_name": product.display_name,
                "uom_name": product.uom_id.name,
                "transfer_qty": 0,
                "transit_qty": 0,
                "actual_transfer_qty": 0
            }

            field_list = ['product_id', 'product_uom_id', 'qty_done']

            transfer_domain = [
                ('product_id', '=', product.id),
                ('date', '>=', date_from), ('date', '<=', date_to),
                ('location_id', 'in', location_ids.ids),
                ('location_dest_id', 'in', dest_location_ids.ids),
                ('location_dest_id.usage', '!=', 'inventory'),
                ('state', '=', 'done'),
                ('picking_type_id.code', '=', 'internal')
            ]
            transfer_moves = self.env["stock.move.line"].read_group(transfer_domain, field_list, ['product_uom_id'], lazy=False)
            transfer_qty = sum(self.env['uom.uom'].browse(m['product_uom_id'][0])._compute_quantity(m['qty_done'], product.uom_id, rounding_method='HALF-UP') for m in transfer_moves)

            transit_domain = [
                ('product_id', '=', product.id),
                ('date', '>=', date_from), ('date', '<=', date_to),
                ('location_id', 'in', location_ids.ids),
                ('location_dest_id', 'in', dest_location_ids.ids),
                ('location_dest_id.usage', '!=', 'inventory'),
                ('picking_id.state', '=', 'src_confirm'),
                ('picking_type_id.code', '=', 'internal')
            ]
            transit_moves = self.env["stock.move.line"].read_group(transit_domain, field_list, ['product_uom_id'], lazy=False)
            transit_qty = sum(self.env['uom.uom'].browse(m['product_uom_id'][0])._compute_quantity(m['qty_done'], product.uom_id, rounding_method='HALF-UP') for m in transit_moves)

            product_dict['transfer_qty'] = transfer_qty
            product_dict['transit_qty'] = transit_qty
            product_dict['actual_transfer_qty'] = transfer_qty + transit_qty

            product_transaction_list.append(product_dict)

        return product_transaction_list


    def preview_pdf(self, report_type: str = "qweb-html"):
        report = self.env.ref("misl_internal_transfer.action_mir_transfer_report")
        report.sudo().write({"report_type": report_type})
        data = self.get_detailed_report_data()
        return report.report_action(self)

    def print_pdf(self):
        report = self.env.ref("misl_internal_transfer.action_mir_transfer_report")
        report.sudo().write({"report_type": "qweb-pdf"})
        data = self.get_detailed_report_data()
        return report.report_action(self)
