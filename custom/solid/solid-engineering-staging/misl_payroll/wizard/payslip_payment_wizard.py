from odoo import api, fields, models, _
from odoo.exceptions import UserError


class PayslipPaymentWizard(models.Model):
    _name = 'payslip.payment.wizard'

    name = fields.Char(string="Name")
    payment_date = fields.Date(default=lambda self: fields.date.today(), string="Payment Date", required=True)
    journal_id = fields.Many2one('account.journal', string='Journal', domain=[('type', 'in', ('bank', 'cash'))],
                                 required=True)
    debit_account_id = fields.Many2one('account.account', string="Debit Account", required=True)
    payslip_line_ids = fields.One2many('payslip.payment.wizard.line', 'wizard_id', string="Payslip Lines")
    total = fields.Float(string="Total", compute="_compute_total", store=True)
    analytic_account_id = fields.Many2one('account.analytic.account', string="Analytic Account", required=True)

    @api.model
    def default_get(self, fields):
        active_model = self._context.get('active_model')
        active_ids = self._context.get('active_ids', [])
        selected_records = self.env[active_model].browse(active_ids)
        data = {}
        if active_model == 'hr.payslip':
            pay_lst = []
            for rec in selected_records:
                pay_lst.append((0, 0, {
                    'payslip_id': rec and rec.id or False,
                }))
            data.update({
                'payslip_line_ids': pay_lst,
            })
        elif active_model == 'hr.payslip.run':
            payslip_lines = [(0, 0, {'payslip_id': payslip and payslip.id or False, }) for payslip in
                             selected_records.mapped('slip_ids').filtered(lambda x: x.state == 'done')]
            data.update({
                'payslip_line_ids': payslip_lines,
            })
        return data

    def button_confirm_payment(self):
        for rec in self:
            move_vals_list = []
            line_items = [
                (0, 0, {
                    'account_id': rec.debit_account_id.id,
                    'analytic_distribution': {rec.analytic_account_id.id: 100},
                    'debit': rec.total,
                    'name': ', '.join(line.number for line in rec.payslip_line_ids if line.payslip_id),
                }),
                (0, 0, {
                    'account_id': rec.journal_id.default_account_id.id,
                    'analytic_distribution': {rec.analytic_account_id.id: 100},
                    'credit': rec.total,
                    'name': ', '.join(line.number for line in rec.payslip_line_ids if line.payslip_id),
                })
            ]
            move_vals_list.append({
                'name': '/',
                'state': 'draft',
                'journal_id': rec.journal_id.id,
                'ref': rec.payslip_line_ids.payslip_id.payslip_run_id.name,
                'date': rec.payment_date,
                'line_ids': line_items,
            })
            move = self.env['account.move'].create(move_vals_list)

            for line in rec.payslip_line_ids:
                if line.payslip_id.state != 'done':
                    raise UserError(_("Payslip must be in done stage before it can be paid."))

                if line.payslip_id.move_id:
                    line.payslip_id.move_id.button_draft()
                    line.payslip_id.move_id.button_cancel()
                    line.payslip_id.move_id.unlink()

                line.payslip_id.write({
                    'move_id': move.id,
                    'state': 'paid'
                })
                line.payslip_id.payslip_run_id.write({'state': 'paid'}) if line.payslip_id.payslip_run_id else False

            move.action_post()

    @api.onchange('payment_date')
    def _onchange_payment_date(self):
        if self.payment_date and self.payment_date > fields.Date.today():
            raise UserError("Payment Date cannot be in the future")

    @api.depends('payslip_line_ids')
    def _compute_total(self):
        for rec in self:
            rec.total = sum(line.net_wage for line in rec.payslip_line_ids)


class PayslipPaymentWizardLine(models.Model):
    _name = 'payslip.payment.wizard.line'

    name = fields.Char(string='Payslip')
    wizard_id = fields.Many2one('payslip.payment.wizard')
    payslip_id = fields.Many2one('hr.payslip', 'Payslip')
    employee_id = fields.Many2one('hr.employee', related="payslip_id.employee_id", string='Employee')
    number = fields.Char(string="Reference", related="payslip_id.number")
    net_wage = fields.Monetary(string="Net Salary", related="payslip_id.net_wage")
    currency_id = fields.Many2one('res.currency', related="payslip_id.currency_id")
    journal_id = fields.Many2one('account.journal', related="payslip_id.journal_id", string='Payment Journal')
    move_id = fields.Many2one('account.move', related="payslip_id.move_id", string="Journal Entry")
