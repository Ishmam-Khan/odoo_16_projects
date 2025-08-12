from odoo import api, fields, models, _
from datetime import timedelta
from odoo.exceptions import UserError


def get_years():
    year_list = []
    for i in range(2000, 2099):
        year_list.append((str(i), str(i)))
    return year_list


class AccountMove(models.Model):
    _inherit = 'account.move'

    contract_ref = fields.Char(string='Contract Reference')
    attention = fields.Html(string='Attn')
    deadline = fields.Date(compute='_compute_deadline')
    total_paid_amount = fields.Monetary(string='Total Paid Amount', compute='_compute_total_paid_amount', store=False)
    invoice_month = fields.Selection([
        ('jan', 'January'), ('feb', 'February'), ('mar', 'March'), ('apr', 'April'), ('may', 'May'), ('jun', 'June'),
        ('jul', 'July'), ('aug', 'August'), ('sep', 'September'), ('oct', 'October'), ('nov', 'November'),
        ('dec', 'December')
    ])
    invoice_year = fields.Selection(get_years(), string="Invoice Year")
    can_edit_account_date = fields.Boolean(string='Can edit Accounting Date',
                                           compute='_compute_can_edit_account_date')

    @api.depends('date')
    def _compute_can_edit_account_date(self):
        for rec in self:
            if self.env.user.has_group('solid_account.solid_account_can_edit_accounting_date'):
                rec.can_edit_account_date = True
            else:
                rec.can_edit_account_date = False

    @api.depends('invoice_date','invoice_payment_term_id')
    def _compute_deadline(self):
        for record in self:
            if record.invoice_date and record.invoice_payment_term_id:
                invoice_date = fields.Date.from_string(record.invoice_date)
                deadline = invoice_date + timedelta(days=record.invoice_payment_term_id.line_ids.days)
                record.deadline = fields.Date.to_string(deadline)
            else:
                record.deadline = False

    def get_tax_value(self):
        tax_group_data = []
        if self.tax_totals.get('groups_by_subtotal'):
            groups = dict(self.tax_totals['groups_by_subtotal'])

            for key,values in groups.items():
                if key == 'Untaxed Amount':
                    for tax_group in values:
                        tax_group_data.append(tax_group)

        return tax_group_data

    @api.depends('amount_total', 'amount_residual')
    def _compute_total_paid_amount(self):
        for record in self:
            record.total_paid_amount = record.amount_total - record.amount_residual

    # @api.model
    # def create(self, vals):
    #     ref = vals.get('ref')
    #     if ref:
    #         # Search for any existing record with the same 'ref'
    #         existing = self.search([('ref', '=', ref), ('move_type', '=', 'in_invoice')], limit=1)
    #         if existing:
    #             raise UserError("The Bill Reference must be unique!")
    #     return super(AccountMove, self).create(vals)
    #
    # def write(self, vals):
    #     if 'ref' in vals:
    #         ref = vals.get('ref')
    #         if self.move_type == 'in_invoice'
    #         if ref:
    #             # Search for any existing record with the same 'ref'
    #             existing = self.search([
    #                 ('ref', '=', ref), ('move_type', '=', 'in_invoice')], limit=1)
    #             if existing:
    #                 raise UserError("The Bill Reference must be unique!")
    #     return super(AccountMove, self).write(vals)

    @api.constrains('ref', 'move_type')
    def _check_bill_no(self):
        for rec in self:
            if rec.move_type == 'in_invoice':
                existing = self.search([('ref', '=', rec.ref), ('move_type', '=', 'in_invoice'), ('id', '!=', rec.id)],
                                       limit=1)
                if existing:
                    raise UserError("The Bill Reference must be unique!")
