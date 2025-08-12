from odoo import models, fields, api, _
from datetime import datetime
import logging

_logger = logging.getLogger(__name__)

class DeliverySchedule(models.Model):
    _name = 'delivery.schedule'
    _description = 'Delivery Schedule'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'delivery_date desc'

    user_id = fields.Many2one('res.users', string='User Id', readonly=True)
    name = fields.Char(string='Serial No', copy=False, readonly=True, default='New')
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    create_uid = fields.Many2one('res.users', string='Created By', readonly=True, default=lambda self: self.env.user)
    responsible_person_id = fields.Many2one('res.partner', string='Responsible Partner', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Customer', domain="[('customer_rank', '>', 0)]", required=True, tracking=True)
    delivery_address = fields.Text(string='Delivery Address', tracking=True, required=True)
    sale_order_id = fields.Many2one('sale.order', string='Sales Order', domain="[('partner_id', '=', partner_id)]", tracking=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', tracking=True)
    delivery_date = fields.Date(string='Delivery Date', required=True, tracking=True)
    delivery_time = fields.Selection([('day', 'Day'), ('night', 'Night')], string='Delivery Time', tracking=True)
    vehicle_details = fields.Text(string='Vehicle Details')
    product_line_ids = fields.One2many('delivery.schedule.line', 'schedule_id', string='Product Details')
    note = fields.Text(string='Notes')
    state = fields.Selection([
        ('new', 'New'),
        ('done', 'Delivery Done'),
        ('cancel', 'Cancelled')
    ], default='new', tracking=True)
    pumping_status = fields.Selection(
        string="Pumping Status",
        selection=[
            ("with", "With Pump"),
            ("non", "Non Pump")
        ], tracking=True
    )
    product_type = fields.Selection(
        string="Product Type",
        selection=[("bag", "By Bag"), ("bulk", "In Bulk")
        ], tracking=True
    )
    transport_mode = fields.Selection(
        string="Transport Mode",
        selection=[
            ("customer", "Party Carrying (Road)"),
            ("pcriver", "Party Carrying (River)"),
            ("company", "Company Carrying (Road)"),
            ("ccriver", "Company Carrying (River)")
        ], tracking=True
    )
    display_products = fields.Char(string="Products", compute="_compute_display_fields", store=True)
    display_uoms = fields.Char(string="UOMs", compute="_compute_display_fields", store=True)
    display_boms = fields.Char(string="BOMs", compute="_compute_display_fields", store=True)
    display_scheduled_qtys = fields.Char(string="Scheduled Quantities", compute="_compute_display_fields",
                                         store=True)
    @api.depends('product_line_ids.product_id', 'product_line_ids.uom_id', 'product_line_ids.bom_id', 'product_line_ids.scheduled_qty')
    def _compute_display_fields(self):
        for rec in self:
            rec.display_products = ", ".join(filter(None, [line.product_id.display_name for line in rec.product_line_ids]))
            rec.display_uoms = ", ".join(filter(None, [line.uom_id.name for line in rec.product_line_ids]))
            rec.display_boms = ", ".join(filter(None, [line.bom_id.display_name for line in rec.product_line_ids]))
            rec.display_scheduled_qtys = ", ".join(
                filter(None, [str(line.scheduled_qty) for line in rec.product_line_ids if line.scheduled_qty]))

    @api.onchange('sale_order_id')
    def onchange_sale_order_id(self):
        for rec in self:
            if rec.sale_order_id:
                rec.warehouse_id = rec.sale_order_id.warehouse_id.id
                rec.product_type = rec.sale_order_id.product_type
                rec.transport_mode = rec.sale_order_id.transport_mode
                rec.pumping_status = rec.sale_order_id.pumping_status

                line_ids = []

                for sol in rec.sale_order_id.order_line:
                    line_ids.append((0, 0, {
                        'product_id': sol.product_id.id,
                        'uom_id': sol.product_uom.id,
                        'available_qty': sol.product_uom_qty - sol.qty_delivered,
                        'bom_id': sol.auto_mo_bom_id.id if sol.auto_mo_bom_id else False,
                    }))

                rec.product_line_ids = [(5, 0, 0)] + line_ids
            else:
                rec.warehouse_id = False
                rec.product_type = False
                rec.transport_mode = False
                rec.pumping_status = False
                rec.product_line_ids = [(5, 0, 0)]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('name', _("New")) == _("New"):
                company = self.env.company
                if 'company_id' in vals:
                    company = self.env['res.company'].browse(vals['company_id'])


                sequence = self.env['ir.sequence'].with_company(company).search([
                    ('code', 'in', ['delivery.schedule.mg', 'delivery.schedule']),
                    ('company_id', '=', company.id)
                ], limit=1, order="code desc")

                vals['name'] = sequence.next_by_id() if sequence else 'DS-NOSEQ'

        return super().create(vals_list)

    def action_mark_done(self):
        for rec in self:
            rec.state = 'done'

    def action_cancel(self):
        for rec in self:
            rec.state = 'cancel'

    def action_reset_to_draft(self):
        for rec in self:
            rec.state = 'new'


class DeliveryScheduleLine(models.Model):
    _name = 'delivery.schedule.line'
    _description = 'Delivery Schedule Line'

    schedule_id = fields.Many2one('delivery.schedule', string='Schedule')
    state = fields.Selection(
        related='schedule_id.state',
        string='State',
        store=True
    )
    product_id = fields.Many2one('product.product', string='Product')
    uom_id = fields.Many2one('uom.uom', string='Unit of Measure', related='product_id.uom_id')
    available_qty = fields.Float(string='Available Quantity', readonly=True)
    scheduled_qty = fields.Float(string='Scheduled Quantity')
    bom_id = fields.Many2one('mrp.bom', string='Bill Of Material')

    # @api.onchange('product_id')
    # def _onchange_product_id(self):
    #     if self.product_id:
    #         return {
    #             'domain': {
    #                 'bom_id': [('product_tmpl_id', '=', self.product_id.product_tmpl_id.id)]
    #             }
    #         }
