from odoo import models, fields, api, _
from odoo.exceptions import ValidationError


class ProcurementEvent(models.Model):
    _name = 'procurement.event'
    _description = 'Procurement Event'
    _inherit = ["mail.thread", "mail.activity.mixin"]

    name = fields.Char('Reference', readonly=True, default='New', required=True, copy=False)
    user_id = fields.Many2one('res.users', string='Purchase Representative', default=lambda self: self.env.user,
                              required=True)
    deadline = fields.Datetime(string='Procurement Deadline', tracking=True, required=True)
    origin = fields.Char(string='Source Document', tracking=True)
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', tracking=True, required=True)
    requisition_id = fields.Many2one('requisition.master', tracking=True, copy=False)
    currency_id = fields.Many2one('res.currency', default=lambda self: self.env.company.currency_id, tracking=True,
                                  required=True, string='Currency')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirm', 'Ongoing'),
            ('close', 'Closed'),
            ('cancel', 'Cancelled')
        ], string='State', readonly=True, default='draft', tracking=True, required=True,copy=False
    )
    note = fields.Html(string='Note')
    procurement_line_ids = fields.One2many('procurement.event.line', 'procurement_id', string='Procurement Lines')
    rfq_generated = fields.Boolean(default=False, readonly=True, copy=False)
    purchase_ids = fields.One2many('purchase.order', 'procurement_id', string='RFQs/Orders')
    purchase_count = fields.Integer(compute='compute_purchase_count')
    cs_count = fields.Integer(
        compute='_compute_cs_number', string='Number of CS')
    cs_ids = fields.One2many('comparative.statement', 'procurement_id', string='Comparative Statements')
    cs_generated = fields.Boolean(default=False, readonly=True, copy=False)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company)
    regenerate_po = fields.Boolean(compute='compute_regenerate_po')
    purchase_group_id = fields.Many2one('purchase.order.group')
    regenerate_cs = fields.Boolean(compute='compute_regenerate_cs')

    @api.depends('purchase_ids.order_line')
    def compute_regenerate_cs(self):
        for rec in self:
            if any(not pol.cs_id for pol in rec.purchase_ids.mapped('order_line')):
                rec.regenerate_cs = True
            else:
                rec.regenerate_cs = False

    @api.depends('procurement_line_ids.generate_po')
    def compute_regenerate_po(self):
        for rec in self:
            if any(line.generate_po for line in rec.procurement_line_ids):
                rec.regenerate_po = True
            else:
                rec.regenerate_po = False

    def compute_purchase_count(self):
        for rec in self:
            rec.purchase_count = len(rec.purchase_ids)

    def _compute_cs_number(self):
        for requisition in self:
            requisition.cs_count = len(requisition.cs_ids)

    @api.onchange('requisition_id')
    def onchange_requisition_id(self):
        for rec in self:
            if rec.requisition_id:
                requisition = rec.requisition_id
                rec.origin = requisition.name
                rec.warehouse_id = requisition.warehouse_id.id
                rec.deadline = requisition.date_required
                procurement_lines = []
                for prod_line in requisition.prod_serv_requisition_id:
                    if prod_line.remaining_qty > 0:
                        line_vals = self.get_line_values(prod_line)
                        procurement_lines.append(line_vals)

                rec.procurement_line_ids = [(6, 0, [])]

                rec.procurement_line_ids = [(0, 0, dict_item) for dict_item in procurement_lines]

            else:
                rec.origin = False
                rec.warehouse_id = False
                rec.deadline = False

    def get_line_values(self, prod_line):
        return {
            'product_id': prod_line.product_id.id,
            'qty': prod_line.remaining_qty,
            'uom_id': prod_line.product_uom_id.id,
            'requisition_line_id': prod_line.id,
        }

    def action_confirm(self):
        self.ensure_one()
        if self.state == 'draft':
            self.write(
                {
                    'state': 'confirm'
                }
            )

    def generate_rfq(self):
        self.ensure_one()
        vendor_wise_po = {po.partner_id.id: po.id for po in self.purchase_ids}
        procurement_line_ids = self.procurement_line_ids.filtered(lambda pl: pl.generate_po)
        if not self.purchase_group_id:
            self.purchase_group_id = self.env['purchase.order.group'].create({})

        for line in procurement_line_ids:
            for vendor in line.partner_ids:
                if vendor.id in vendor_wise_po:
                    po = self.env['purchase.order'].sudo().browse(vendor_wise_po[vendor.id])
                    po_line = self.env['purchase.order.line'].sudo().search([('order_id', '=', po.id),
                                                                             ('product_id', '=', line.product_id.id)])
                    if po_line:
                        po_line.product_qty = line.qty
                        po_line.product_uom = line.uom_id.id
                    else:
                        self.env['purchase.order.line'].create(
                            {
                                'product_id': line.product_id.id,
                                'procurement_line_id': line.id,
                                'product_qty': line.qty,
                                'product_uom': line.uom_id.id,
                                'date_planned': self.deadline,
                                'custom_requisition_line_id': line.requisition_line_id.id,
                                'order_id': po.id
                            }
                        )
                else:
                    po = self.env['purchase.order'].create({
                        'partner_id': vendor.id,
                        'procurement_id': self.id,
                        'custom_requisition_id': self.requisition_id.id,
                        'picking_type_id': self.warehouse_id.in_type_id.id,
                        'date_order': self.deadline,
                        'requisition_id': False,
                        'order_line': [(0, 0, {
                            'product_id': line.product_id.id,
                            'procurement_line_id': line.id,
                            'product_qty': line.qty,
                            'product_uom': line.uom_id.id,
                            'date_planned': self.deadline,
                            'custom_requisition_line_id': line.requisition_line_id.id})],
                    })
                    vendor_wise_po[vendor.id] = po.id
                    po.purchase_group_id = self.purchase_group_id

            line.write(
                {
                    'generate_po': False
                }
            )

        self.write(
            {
                'rfq_generated': True
            }
        )

    def create_cs(self):
        purchase_order_lines = self.purchase_ids.mapped('order_line').filtered(
            lambda pl: not pl.cs_id and pl.cs_id.state != 'cancel')
        for pol in purchase_order_lines:
            existing_cs = self.env['comparative.statement'].search([
                ('procurement_id', '=', self.id),
                ('product_id', '=', pol.product_id.id),
                ('state', '=', 'draft')])

            if existing_cs:
                pol.cs_id = existing_cs.id

            else:
                new_cs = self.env['comparative.statement'].create({
                        'requester': self.user_id.id,
                        'request_date': fields.Datetime.today(),
                        'procurement_id': self.id,
                        'custom_requisition_id': self.requisition_id.id,
                        'product_id': pol.product_id.id,
                        'deadline': self.deadline
                    })
                pol.cs_id = new_cs.id

        self.write(
            {
                'cs_generated': True
            }
        )

    def action_close(self):
        self.ensure_one()
        if self.state == 'confirm':
            for rfq in self.purchase_ids.filtered(lambda po: po.state == 'draft'):
                rfq.button_cancel()

            self.write(
                {
                    'state': 'close'
                }
            )

    def action_cancel(self):
        self.ensure_one()
        if self.state == 'draft':
            self.write(
                {
                    'state': 'cancel'
                }
            )

    @api.model
    def create(self, values):
        sequence = self.env["ir.sequence"].next_by_code("procurement.event")
        values['name'] = sequence

        res = super(ProcurementEvent, self).create(values)
        return res

    def action_compare_alternative_lines(self):
        ctx = dict(
            self.env.context,
            search_default_groupby_product=True,
            purchase_order_id=self.purchase_ids[0].id,
        )
        view_id = self.env.ref('purchase_requisition.purchase_order_line_compare_tree').id
        return {
            'name': _('Compare Order Lines'),
            'type': 'ir.actions.act_window',
            'view_mode': 'list',
            'res_model': 'purchase.order.line',
            'views': [(view_id, "list")],
            'domain': [('order_id', 'in', self.purchase_ids.ids), ('display_type', '=', False)],
            'context': ctx,
        }


class ProcurementEventLine(models.Model):
    _name = 'procurement.event.line'

    procurement_id = fields.Many2one('procurement.event', string='Procurement')
    product_id = fields.Many2one('product.product', string='Product', required=True)
    qty = fields.Float(string='Quantity', default=1, required=True)
    uom_id = fields.Many2one('uom.uom', string='Unit Of Measure', required=True)
    partner_ids = fields.Many2many('res.partner', string='Vendors', domain="[('is_vendor', '=', True)]", required=True)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirm', 'Ongoing'),
            ('close', 'Closed'),
            ('cancel', 'Cancelled')
        ], string='State', related='procurement_id.state', store=True
    )
    remarks = fields.Char(string='Remarks')
    requisition_line_id = fields.Many2one('requisition.product.service', string='Requisition Line ID')
    generate_po = fields.Boolean(default=True)

    @api.onchange('product_id')
    def onchange_product_id(self):
        self.ensure_one()
        self.uom_id = self.product_id.uom_po_id

    @api.constrains('qty')
    def check_qty(self):
        for rec in self:
            if rec.qty <= 0:
                raise ValidationError(_('Quantity must be greater than zero'))

    @api.onchange('partner_ids', 'qty')
    def onchange_partner_ids(self):
        for rec in self:
            rec.generate_po = True



