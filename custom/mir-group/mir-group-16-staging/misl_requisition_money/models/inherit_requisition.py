from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class RequisitionMaster(models.Model):
    _inherit = 'requisition.master'

    money_requisition_id = fields.One2many("requisition.money", "requisition_id")
    requisition_type = fields.Selection(
        selection_add=[("money", "Money")], ondelete={'money': 'set default'}
    )
    item_type = fields.Selection(
        selection_add=[("money", "Money")], ondelete={'money': 'set default'}
    )

    requested_amount = fields.Float(
        "Requested Amount", compute="_compute_total_amount", store=True
    )
    total_amount = fields.Float(
        "Approved Amount", compute="_compute_total_amount", store=True
    )

    money_requisition_ids = fields.One2many(
        "requisition.master",
        "master_requisition",
        string="Money Requisitions",
        domain=[("requisition_type", "=", "money")],
    )
    money_requisition_count = fields.Integer(
        compute="_compute_money_requisition", string="No of Money Requisition"
    )
    approve_money = fields.Boolean(
        related="next_stage_id.approve_money"
    )
    total_received_money = fields.Float(string='Total Received Money', compute='_compute_total_received_money',
                                        store=True)
    remaining_amount = fields.Float(string='Total Remaining Amount', compute='_compute_remaining_amount', store=True)
    journal_id = fields.Many2one('account.journal', string='Journal', domain="[('type', 'in', ['bank', 'cash'])]")
    credit_account_id = fields.Many2one('account.account', string='Credit Account', copy=False)
    move_id = fields.Many2one('account.move', string='Journal Entry', readonly=True)
    money_purchase_ids = fields.One2many('purchase.order', 'money_requisition_id', string="RFQs/Orders", copy=False)
    money_purchase_count = fields.Integer(compute='_compute_money_purchase_count')
    pay_to = fields.Char(string="Pay To", states={"closed": [("readonly", True)]})
    user_can_cancel = fields.Boolean(compute='_compute_user_can_cancel')
    # payment_method = fields.Selection([('manual', 'Manual'), ('cheque', 'Cheque')], string='Payment Method', default='manual')

    def _compute_user_can_cancel(self):
        if self.state == 'approved' and self.env.user.has_group('misl_requisition.misl_requisition_admin'):
            self.user_can_cancel = True
        else:
            self.user_can_cancel = False

    @api.onchange('journal_id')
    def onchange_journal_id(self):
        if self.journal_id:
            self.credit_account_id = self.journal_id.default_account_id.id

    def _compute_money_purchase_count(self):
        for rec in self:
            rec.money_purchase_count = len(rec.money_purchase_ids)

    @api.depends('item_type', 'requisition_type', 'total_amount', 'total_received_money')
    def _compute_remaining_amount(self):
        for rec in self:
            if rec.item_type == 'money' and rec.requisition_type == 'use':
                rec.remaining_amount = rec.requested_amount - rec.total_received_money
            else:
                rec.remaining_amount = 0

    @api.depends('money_requisition_id.received_money', 'item_type', 'requisition_type')
    def _compute_total_received_money(self):
        for rec in self:
            if rec.item_type == 'money' and rec.requisition_type == 'use':
                rec.total_received_money = sum(line.received_money for line in rec.money_requisition_id)

            else:
                rec.total_received_money = 0

    def get_master_req_domain(self, rec):
        domain = super(RequisitionMaster, self).get_master_req_domain(rec)
        if rec.requisition_type == 'money':
            domain = [("requisition_type", "=", "use"),
                      ("state", "=", "approved"),
                      ("item_type", "=", "money")]

        return domain

    @api.depends("money_requisition_id.amount", "money_requisition_id.approved_amount")
    def _compute_total_amount(self):
        for rec in self:
            rec.total_amount = sum(
                line.approved_amount
                for line in rec.money_requisition_id
            )
            rec.requested_amount = sum(
                line.amount for line in rec.money_requisition_id
            )

    def _compute_money_requisition(self):
        for requisition in self:
            requisition.money_requisition_count = len(
                requisition.money_requisition_ids
            )

    @api.onchange("requisition_type", "item_type")
    def onchange_type_id(self):
        super(RequisitionMaster, self).onchange_type_id()
        if self.requisition_type == "money":
            self.item_type = "money"

    @api.onchange("master_requisition")
    def onchange_master_requisition(self):
        super(RequisitionMaster, self).onchange_master_requisition()
        if self.requisition_type == "money" and self.item_type == "money":
            req_type = self.requisition_type
            if self.master_requisition:
                lines = [
                    {
                        "product_id": line.product_id,
                        "amount": line.amount,
                        "reason": line.reason,
                        "master_requisition_line_id": line.id
                    }
                    for line in self.master_requisition.money_requisition_id
                ]

                self.money_requisition_id = [(6, 0, [])]
                self.money_requisition_id = [(0, 0, item) for item in lines]
                self.requester_department_id = self.master_requisition.requester_department_id.id
            else:
                self.money_requisition_id = [(6, 0, [])]
                self.master_requisition = False
                self.requisition_type = req_type

    @api.model
    def create(self, vals):
        # We generate a standard reference
        if vals.get('name', '/') == '/':
            if vals.get('requisition_type') == 'money':
                sequence = self.env["ir.sequence"].next_by_code("requisition.money")
            else:
                sequence = '/'

            if sequence != '/':
                code = 'REQ-'

                if vals.get('requester_department_id'):
                    dept_name = self.env["hr.department"].browse(vals.get('requester_department_id')).name[:3].upper()
                    code += dept_name + "-"

                code += sequence
            else:
                code = sequence
            vals['name'] = code
        if vals.get("item_type") and vals.get("item_type") in ("money",):
            if not (vals.get("money_requisition_id")):
                raise UserError(_("You cannot create an empty requisition!"))
        if vals.get("item_type") == "money" and not self.user_has_groups(
                "misl_requisition_money.misl_requisition_money"
        ):
            raise UserError(_("You dont have access to create Money Requisition"))

        requisition = super(RequisitionMaster, self).create(vals)

        return requisition

    def action_post(self):
        if self.requisition_type == 'money' and not (self.journal_id and self.credit_account_id and self.payment_date):
            raise ValidationError(_('You must set Journal, Credit Account and Payment Date First'))
        move_lines = []
        for line in self.money_requisition_id:
            move_lines.append((0, 0,
                               {
                                   'account_id': line.product_id.property_account_expense_id.id or line.product_id.categ_id.property_account_expense_categ_id.id,
                                   'currency_id': self.company_id.currency_id.id,
                                   'debit': line.amount,
                                   'credit': 0.0}))

        move_lines.append((0, 0,
                           {
                               'account_id': self.credit_account_id.id,
                               'currency_id': self.company_id.currency_id.id,
                               'credit': self.requested_amount,
                               'debit': 0.0}))
        move = self.env['account.move'].create(
            {
                'move_type': 'entry',
                'date': self.payment_date,
                'journal_id': self.journal_id.id,
                'ref': self.name,
                'line_ids': move_lines
            }
        )
        move.action_post()

        self.write(
            {
                'move_id': move.id
            }
        )

        self.action_close()

    def action_cancel(self):
        for rec in self:
            if rec.requisition_type == 'money' and len(rec.money_purchase_ids.filtered(lambda po: po.state != 'cancel')) > 0:
                raise ValidationError(_('Some Po is linked to this Money Requisition. Please cancel them first'))
        super(RequisitionMaster, self).action_cancel()
        if rec.requisition_type == 'money' and rec.move_id and rec.move_id.state == 'posted':
            rec.move_id.button_draft()
            rec.move_id.button_cancel()


class MoneyRequisition(models.Model):
    """
    This model is responsible for money requisition related data and workflows.

    """
    _name = 'requisition.money'
    _order = 'id desc'
    _description = 'This model is used for money requisition management.'

    def _default_employee(self):
        return self.env['hr.employee'].search([('user_id', '=', self.env.user.id)], limit=1)

    requisition_line_ids = fields.One2many('requisition.line','money_requisition_id', string='Requisition Line')
    requisition_id = fields.Many2one('requisition.master', ondelete='cascade')
    requisition_reference = fields.Char(related="requisition_id.name")
    product_id = fields.Many2one('product.product', string="Expense", required=True)

    employee_id = fields.Many2one('hr.employee', related='requisition_id.employee_id', store=True)
    company_id = fields.Many2one('res.company', related='requisition_id.company_id', store=True)
    requisition_type = fields.Selection(related='requisition_id.requisition_type', string='Requisition Type')

    item_type = fields.Selection(related='requisition_id.item_type', string='Item Type')

    amount = fields.Float(string='Amount', required=True, digits=(16, 2))
    approved_amount = fields.Float(string='Approved Amount', compute='_compute_received_money', store=True)
    # expense_type = fields.Char(string='Expense Sector', required=True)
    reason = fields.Char(string="Reason")
    # purpose = fields.Many2one('requisition.purpose', 'Purpose', required=True)
    master_requisition_line_id = fields.Many2one('requisition.money', 'Master Requisition Line')
    money_requisition_line_ids = fields.One2many('requisition.money', 'master_requisition_line_id', string='Lines')
    received_money = fields.Float(string='Received Money', compute='_compute_received_money', store=True)
    remaining_amount = fields.Float(string='Remaining Amount', compute='_compute_remaining_amount', store=True)

    @api.depends('money_requisition_line_ids.amount', 'item_type', 'requisition_type')
    def _compute_received_money(self):
        for rec in self:
            if rec.item_type == 'money' and rec.requisition_type == 'use':
                rec.received_money = sum(
                    line.amount for line in rec.money_requisition_line_ids if line.requisition_id.state == 'closed')
                rec.approved_amount = sum(
                    line.amount for line in rec.money_requisition_line_ids if line.requisition_id.state in ('approved', 'closed'))

            else:
                rec.received_money = 0

    @api.depends('amount', 'received_money', 'item_type', 'requisition_type')
    def _compute_remaining_amount(self):
        for rec in self:
            if rec.item_type == 'money' and rec.requisition_type == 'use':
                rec.remaining_amount = rec.amount - rec.received_money
            else:
                rec.remaining_amount = 0

    def write(self, vals):
        tracking_notes = []
        if vals.get('amount'):
            message = "\t\t" + u'\u2022' + " Requested Amount Updated for Expense {}".format(self.product_id.name) + "\n" + str(self.amount) + u'\u2192' + str(vals['amount'])
            tracking_notes += [message]

        if vals.get('product_id'):
            message = "\t\t" + u'\u2022' + " Expense Name Changed" + "\n" + str(self.product_id.name) + u'\u2192' + self.env['product.product'].browse(vals['product_id']).name
            tracking_notes += [message]

        result = super(MoneyRequisition, self).write(vals)
        for note in tracking_notes:
            self.requisition_id.message_post(body=note)

        return result
