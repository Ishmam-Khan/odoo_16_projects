from odoo import api, fields, models
from datetime import timedelta


class AccountMoveLine(models.Model):
    _inherit = 'account.move.line'

    vat = fields.Char(related="partner_id.vat", string="VAT")
    bill_ref = fields.Char(string="Bill Reference", compute="_compute_bill_ref")

    @api.depends('payment_id', 'move_id')
    def _compute_bill_ref(self):
        for line in self:
            if line.payment_id:
                bills = line.payment_id.reconciled_bill_ids
                refs = [str(bill.ref) for bill in bills if bill.ref]
                line.bill_ref = ', '.join(refs) if refs else False
            else:
                # If no payment_id, use the ref of the related move (journal entry or bill)
                line.bill_ref = line.move_id.ref if line.move_id.ref else False

