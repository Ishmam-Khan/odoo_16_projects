from odoo import fields, models, api


class SaleOrder(models.Model):
    _inherit = "sale.order"

    product_type = fields.Selection(
        string="Product Type",
        selection=[("bag", "By Bag"), ("bulk", "In Bulk")],
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    transport_mode = fields.Selection(
        string="Transport Mode",
        selection=[
            ("customer", "Party Carrying (Road)"),
            ("pcriver", "Party Carrying (River)"),
            ("company", "Company Carrying (Road)"),
            ("ccriver", "Company Carrying (River)"),
        ],
        default="customer",
        readonly=True,
        states={"draft": [("readonly", False)]},
    )
    pumping_status = fields.Selection(
        string="Pumping Status",
        selection=[
            ("with", "With Pump"),
            ("non", "Non Pump"),
        ],
        states={"sale": [("readonly", True)]},
    )

    so_reference = fields.Char(
        string="SO/WO Reference",
        states={"sale": [("readonly", True)], "done": [("readonly", True)]},
    )

    special_instructions = fields.Text(string="Special Instructions")

    # private information for private group (group_sale_private)
    amount_total = fields.Monetary(groups="mir_sales.group_sale_private")
    amount_tax = fields.Monetary(groups="mir_sales.group_sale_private")
    amount_untaxed = fields.Monetary(groups="mir_sales.group_sale_private")
    margin = fields.Monetary(groups="mir_sales.group_sale_private")
    margin_percent = fields.Float(groups="mir_sales.group_sale_private")
    amount_untaxed = fields.Monetary(groups="mir_sales.group_sale_private")
    tax_totals = fields.Binary(groups="mir_sales.group_sale_private")

    has_private_access = fields.Boolean(compute="_compute_has_private_access")
    has_accountant_access = fields.Boolean(compute="_compute_has_accountant_access")

    state = fields.Selection(
        selection_add=[("sm_approved", "Sales Admin Approved"), ("sh_approved", "Sales Head Approved"),
                       ("sale",)])

    project_name = fields.Text(string="Project Name")

    product_names = fields.Char(string='Product Names', compute='_compute_product_names', store=True)
    order_qty = fields.Float(string='Order Quantity', compute='_compute_order_qty', store=True)
    delivered_qty = fields.Float(string='Delivered Quantity', compute='_compute_delivered_qty', store=True)
    due_qty = fields.Float(string='Due Quantity', compute='_compute_due_qty', store=False)

    @api.depends('order_line.product_id')
    def _compute_product_names(self):
        for order in self:
            product_names = order.mapped('order_line.product_id.display_name')
            order.product_names = ', '.join(product_names)

    @api.depends('order_line.product_uom_qty')
    def _compute_order_qty(self):
        for order in self:
            order.order_qty = sum(order.order_line.mapped('product_uom_qty'))

    @api.depends('order_line.qty_delivered')
    def _compute_delivered_qty(self):
        for order in self:
            order.delivered_qty = sum(order.order_line.mapped('qty_delivered'))

    @api.depends('order_qty', 'delivered_qty')
    def _compute_due_qty(self):
        for order in self:
            order.due_qty = order.order_qty - order.delivered_qty

    def _compute_has_accountant_access(self):
        for rec in self:
            rec.has_accountant_access = self.env.user.has_group(
                "mir_sales.group_sale_confirmation_manager") or self.env.user.has_group(
                "mir_sales.group_sale_manager") or self.env.user.has_group("mir_sales.group_sale_head")

    @api.depends("user_id")
    def _compute_has_private_access(self):
        for rec in self:
            rec.has_private_access = self.env.user.has_group("mir_sales.group_sale_private")

    def approve_sale_manager(self):
        for rec in self:
            if rec.state == 'draft':
                rec.state = 'sm_approved'

    def approve_sales_head(self):
        for rec in self:
            if rec.state == 'sm_approved':
                rec.state = 'sh_approved'

    def action_confirm(self):
        res = super(SaleOrder, self).action_confirm()
        for order in self:
            for picking in order.picking_ids:
                picking.pumping_status = order.pumping_status
        return res


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # private information for private group (group_sale_private)
    discount = fields.Float(groups="mir_sales.group_sale_private")
    price_tax = fields.Float(groups="mir_sales.group_sale_private")
    price_reduce = fields.Float(groups="mir_sales.group_sale_private")
    margin_percent = fields.Float(groups="mir_sales.group_sale_private")
    margin = fields.Float(groups="mir_sales.group_sale_private")
    purchase_price = fields.Float(groups="mir_sales.group_sale_private")
    tax_id = fields.Many2many(groups="mir_sales.group_sale_private")
    price_subtotal = fields.Monetary(groups="mir_sales.group_sale_private")
    price_total = fields.Monetary(groups="mir_sales.group_sale_private")
    untaxed_amount_invoiced = fields.Monetary(groups="mir_sales.group_sale_private")
    untaxed_amount_to_invoice = fields.Monetary(groups="mir_sales.group_sale_private")
    price_reduce_taxexcl = fields.Monetary(groups="mir_sales.group_sale_private")
    price_reduce_taxinc = fields.Monetary(groups="mir_sales.group_sale_private")
    factory_cost = fields.Float(string='Factory Cost', groups="mir_sales.group_sale_private")
    carrying_cost = fields.Float(string='Carrying Cost', groups="mir_sales.group_sale_private")
    product_tmpl_id = fields.Many2one('product.template', related='product_id.product_tmpl_id')
    auto_mo_bom_id = fields.Many2one('mrp.bom', string='Bill Of Material')

    @api.depends('factory_cost', 'carrying_cost', 'product_id', 'product_uom', 'product_uom_qty')
    def _compute_price_unit(self):
        for line in self:
            if line.qty_invoiced > 0:
                continue
            if not line.product_uom or not line.product_id or not line.order_id.pricelist_id:
                line.price_unit = 0.0
            elif line.factory_cost or line.carrying_cost:
                line.price_unit = line.factory_cost + line.carrying_cost
            else:
                price = line.with_company(line.company_id)._get_display_price()
                line.price_unit = line.product_id._get_tax_included_unit_price(
                    line.company_id,
                    line.order_id.currency_id,
                    line.order_id.date_order,
                    'sale',
                    fiscal_position=line.order_id.fiscal_position_id,
                    product_price_unit=price,
                    product_currency=line.currency_id
                )

    @api.onchange('product_id')
    def onchange_product_id_bom(self):
        if not self.product_id:
            self.auto_mo_bom_id = None
        else:
            self.auto_mo_bom_id = self.product_id.auto_mo_bom_id

    def _prepare_procurement_values(self, group_id=False):
        res = super(SaleOrderLine, self)._prepare_procurement_values(group_id)
        res.update({'auto_mo_bom_id': self.auto_mo_bom_id.id})
        return res


class StockRuleInherit(models.Model):
    _inherit = 'stock.rule'

    def _get_stock_move_values(self, product_id, product_qty, product_uom, location_id, name, origin, company_id,
                               values):
        res = super(StockRuleInherit, self)._get_stock_move_values(product_id, product_qty, product_uom, location_id,
                                                                   name, origin, company_id, values)
        res['auto_mo_bom_id'] = values.get('auto_mo_bom_id', False)
        return res
