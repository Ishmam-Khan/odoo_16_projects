from odoo import api, fields, models, SUPERUSER_ID, _
from odoo.exceptions import ValidationError


class ComparativeStatement(models.Model):

    _name = 'comparative.statement'
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = 'id desc'
    _description = 'Comparative Statement'

    name = fields.Char(string='Comparative Statement ID', copy=False, default=False)
    requester = fields.Many2one('res.users', string="Request By")
    request_date = fields.Datetime('Date', copy=False, default=fields.Datetime.now, index=True,
                                   states={'draft': [('readonly', False)]})
    procurement_id = fields.Many2one('procurement.event', string="Procurement", ondelete='cascade')
    custom_requisition_id = fields.Many2one('requisition.master', string="Requisition")
    description = fields.Text(string="Description", tracking=True)
    product_id = fields.Many2one('product.product', string="Product")
    procurement_line_id = fields.Many2one('procurement.event.line', ondelete='cascade')
    note = fields.Html(string='Note')
    company_id = fields.Many2one('res.company', related="procurement_id.company_id")
    deadline = fields.Datetime(string='Procurement Deadline', tracking=True, required=True)
    purchase_order_line_ids = fields.One2many('purchase.order.line', 'cs_id', string='Purchase Order Lines')
    best_price = fields.Float('Lowest Price', compute='_compute_best_price', store=True)
    best_date_planned = fields.Datetime('Earliest Arrival', compute='_compute_earliest_arrival', store=True)
    lowest_bidder = fields.Many2one('res.partner', string='Lowest Bidder', compute='_compute_lowest_bidder')
    lowest_po_id = fields.Many2one('purchase.order', string='Lowest PO Reference', compute='_compute_lowest_po_id')
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('confirm', 'Approved'),
            ('cancel', 'Canceled')
        ], default='draft', copy=False, readonly=True, tracking=True
    )
    approved_po = fields.Many2one('purchase.order', string='Approved PO Reference', readonly=True, tracking=True)
    approved_price = fields.Float('Approved Price', readonly=True)
    approved_bidder = fields.Many2one('res.partner', string='Approved Bidder', readonly=True)

    @api.depends('purchase_order_line_ids.price_total', 'purchase_order_line_ids.price_unit')
    def _compute_lowest_po_id(self):
        for rec in self:
            po_price_list = [(pol.order_id, pol.price_unit) for pol in rec.purchase_order_line_ids]
            if po_price_list:
                rec.lowest_po_id = min(po_price_list, key=lambda tup: tup[1])[0]
            else:
                rec.lowest_po_id = False

    @api.depends('purchase_order_line_ids.price_total', 'purchase_order_line_ids.price_unit',
                 'purchase_order_line_ids.partner_id')
    def _compute_lowest_bidder(self):
        for rec in self:
            vendor_price_list = [(pol.partner_id, pol.price_unit) for pol in rec.purchase_order_line_ids]
            if vendor_price_list:
                rec.lowest_bidder = min(vendor_price_list, key=lambda tup: tup[1])[0]
            else:
                rec.lowest_bidder = False

    @api.depends('purchase_order_line_ids.price_total', 'purchase_order_line_ids.price_unit')
    def _compute_best_price(self):
        for rec in self:
            price_list = rec.purchase_order_line_ids.mapped('price_unit')
            if price_list:
                rec.best_price = min(price_list)
            else:
                rec.best_price = 0

    @api.depends('purchase_order_line_ids.date_planned')
    def _compute_earliest_arrival(self):
        for rec in self:
            date_list = rec.purchase_order_line_ids.mapped('date_planned')
            if date_list:
                rec.best_date_planned = max(date_list)
            else:
                rec.best_date_planned = False

    def confirm(self):
        self.ensure_one()
        if self.state == 'draft':
            if not self.approved_po:
                raise ValidationError(_('You must choose one line before confirming the CS'))
            self.write(
                {
                    'state': 'confirm'
                }
            )

    def cancel(self):
        self.ensure_one()
        if self.state == 'draft':
            self.write(
                {
                    'state': 'cancel'
                }
            )

    @api.model
    def create(self, vals):
        vals['name'] = self.env['ir.sequence'].next_by_code('comparative.statement') or '/'
        return super(ComparativeStatement, self).create(vals)

    ##################################### Download CS #########################################
    
    def get_min_price(self):
        recs = self.purchase_order_line_ids.mapped('price_total')
        if recs:
            min_price = min(recs)
        else:
            min_price = 0
        return min_price

    def download_cs(self):
        return self.env.ref('misl_comparative_statement.report_cs').report_action(self)



