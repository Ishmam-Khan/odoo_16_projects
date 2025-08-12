import threading

from odoo import _, api, fields, models
from odoo.exceptions import UserError


class AccountPayment(models.Model):
    _inherit = "account.payment"
    _description = "Account Payments"

    bill_reconcile_move_line_ids = fields.Many2many('account.move.line', readonly=True, duplicate=False)
    payment_amount_in_words = fields.Char(
        string="Amount in Words",
        store=True,
        compute='_compute_payment_amount_in_words',
    )


    @api.depends('currency_id', 'amount')
    def _compute_payment_amount_in_words(self):
        for pay in self:
            if pay.currency_id:
                pay.payment_amount_in_words = pay.currency_id.amount_to_text(pay.amount)
            else:
                pay.payment_amount_in_words = False

    def action_post(self):
        for rec in self:
            if rec.payment_type == 'outbound' and not self.env.user.has_group(
                    'mir_account.group_validate_vendor_payment'):
                raise UserError(_("You don't have permission to validate payment"))

            elif rec.payment_type == 'inbound' and not self.env.user.has_group('mir_account.group_validate_payment'):
                raise UserError(_("You don't have permission to validate payment"))

        confirm_status_payments = self.filtered(
            lambda payment: payment.status == 'confirm' and payment.payment_type == 'outbound')
        if confirm_status_payments:
            raise UserError(_("You cannot post payments that are in the 'CONFIRM' status!"))

        res = super().action_post()
        for rec in self:
            if rec.bill_reconcile_move_line_ids:
                domain = [
                    ('parent_state', '=', 'posted'),
                    ('account_type', 'in', ('asset_receivable', 'liability_payable')),
                    ('reconciled', '=', False),
                ]
                payment_lines = rec.line_ids.filtered_domain(domain)
                lines = rec.bill_reconcile_move_line_ids
                for account in payment_lines.account_id:
                    (payment_lines + lines) \
                        .filtered_domain([('account_id', '=', account.id), ('reconciled', '=', False)]) \
                        .reconcile()
        # call send_sms_payment_confirmation_sms method after posting
            rec.sudo()._send_payment_confirmation_sms()
        return res

    def _send_payment_confirmation_sms(self):
        sms_template = self.env.ref('mir_account.payment_confirm_sms_template')
        if (
            not getattr(threading.current_thread(), "testing", False)
            and not self.env.registry.in_test_mode() and self.payment_type == "inbound"
        ):
            payment = self.filtered(
                lambda s: s.status in ["posted"]
                and (s.partner_id.mobile or s.partner_id.phone)
            )
            for pay in payment:
                pay.sudo()._message_sms_with_template(
                    template=sms_template,
                    partner_ids=pay.partner_id.ids,
                    put_in_queue=False,
                )
