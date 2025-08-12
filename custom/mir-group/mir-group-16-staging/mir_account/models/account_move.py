from odoo import _, api, fields, models
from datetime import timedelta
from odoo.exceptions import UserError
import logging

_logger = logging.getLogger(__name__)


class AccountMove(models.Model):
    _inherit = "account.move"

    sale_id = fields.Many2one(
        "sale.order",
        string="Sale Order",
        domain="[('partner_id','=',partner_id)]",
        readonly=True,
    )
    stock_picking_ids = fields.One2many(
        comodel_name="stock.picking", inverse_name="account_move_id", string="Challans"
    )

    delivery_count = fields.Integer(
        string="Delivery Count", compute="_compute_delivery_count", store=True
    )

    journal_type = fields.Selection(
        related="journal_id.type", store=True, readonly=True, copy=False, invisible=True
    )

    deadline = fields.Date(compute='_compute_deadline')

    def number_to_word(self, number):
        def get_word(n):
            words = {
                0: "",
                1: "One",
                2: "Two",
                3: "Three",
                4: "Four",
                5: "Five",
                6: "Six",
                7: "Seven",
                8: "Eight",
                9: "Nine",
                10: "Ten",
                11: "Eleven",
                12: "Twelve",
                13: "Thirteen",
                14: "Fourteen",
                15: "Fifteen",
                16: "Sixteen",
                17: "Seventeen",
                18: "Eighteen",
                19: "Nineteen",
                20: "Twenty",
                30: "Thirty",
                40: "Forty",
                50: "Fifty",
                60: "Sixty",
                70: "Seventy",
                80: "Eighty",
                90: "Ninety",
            }
            if n <= 20:
                return words[n]
            else:
                ones = n % 10
                tens = n - ones
                return words[tens] + " " + words[ones] if ones else words[tens]

        def get_all_word(n):
            d = [100, 10, 100, 100]
            v = ["", "Hundred And", "Thousand", "Lakh"]
            w = []
            for i, x in zip(d, v):
                t = get_word(n % i)
                if t != "":
                    t += " " + x
                w.append(t.rstrip(" "))
                n = n // i
            w.reverse()
            w = " ".join(w).strip()
            if w.endswith("And"):
                w = w[:-3]
            return w

        arr = str(number).split(".")
        number = int(arr[0])
        crore = number // 10000000
        number = number % 10000000
        word = ""
        if crore > 0:
            word += get_all_word(crore)
            word += " crore "
        word += get_all_word(number).strip() + " Taka"
        if len(arr) > 1:
            if int(arr[1]) == 0:
                return word + " Only"
            if len(arr[1]) == 1:
                arr[1] += "0"
            word += " and " + get_all_word(int(arr[1])) + " Paisa" + " Only"
        return word

    @api.depends("stock_picking_ids")
    def _compute_delivery_count(self):
        for rec in self:
            rec.delivery_count = len(rec.stock_picking_ids)

    def action_view_delivery(self):
        self.ensure_one()

        action = {
            "name": _("Delivery"),
            "type": "ir.actions.act_window",
            "res_model": "stock.picking",
            "context": {"create": False},
        }

        if len(self.stock_picking_ids) == 1:
            action.update({"view_mode": "form", "res_id": self.stock_picking_ids.id})
        else:
            action.update(
                {
                    "view_mode": "tree,form",
                    "domain": [("id", "in", self.stock_picking_ids.ids)],
                }
            )

        return action

    @api.depends('invoice_date', 'invoice_payment_term_id')
    def _compute_deadline(self):
        for record in self:
            if record.invoice_date and record.invoice_payment_term_id:
                invoice_date = fields.Date.from_string(record.invoice_date)
                deadline = invoice_date + timedelta(days=record.invoice_payment_term_id.line_ids.days)
                record.deadline = fields.Date.to_string(deadline)
            else:
                record.deadline = False

    @api.onchange("invoice_date")
    def _onchange_invoice_date(self):
        if self.move_type == 'in_invoice':
            self.date = fields.Date.context_today(self)

    def write(self, vals):
        res = super().write(vals)
        if "move_type" in vals and "move_type" == "in_invoice":
            if "invoice_date" in vals:
                self.write({'date': fields.Date.context_today(self)})
        return res

    def _auto_reconciliation_payment(self):
        unpaid_partial_paid_bills = self.env['account.move'].sudo().search(
            [('state', '=', 'posted'), ('payment_state', 'in', ('partial', 'not_paid')),
             ('move_type', '=', 'in_invoice')], order='invoice_date asc')

        for bill in unpaid_partial_paid_bills:
            if bill.invoice_has_outstanding:
                outstanding_debit_credit = bill.invoice_outstanding_credits_debits_widget

                for entry in outstanding_debit_credit['content']:
                    lines = self.env['account.move.line'].sudo().browse(entry['id'])

                    if lines.reconciled:
                        continue
                    payable_lines = bill.line_ids.filtered(
                        lambda line: line.account_id == lines[0].account_id and not line.reconciled
                    )
                    lines += payable_lines
                    try:
                        lines.reconcile()
                    except UserError:
                        pass

    def _auto_reconciliation_customer_payment(self):
        _logger.info("Starting auto-reconciliation for customer payments.")
        self.env.cr.execute("""
                SELECT 
                    am.id AS invoice_id, 
                    am.name AS invoice_number, 
                    rp.name AS customer_name, 
                    am.amount_residual AS invoice_due,
                    COALESCE(SUM(aml.balance), 0) AS total_outstanding_credit
                FROM account_move am
                JOIN res_partner rp ON am.partner_id = rp.id
                LEFT JOIN account_move_line aml ON aml.partner_id = am.partner_id
                AND aml.account_id IN (SELECT id FROM account_account WHERE account_type = 'asset_receivable')
                AND aml.balance < 0
                AND aml.reconciled IS FALSE
                LEFT JOIN account_payment ap ON aml.payment_id = ap.id 
                WHERE 
                    am.move_type = 'out_invoice'
                    AND am.state = 'posted'
                    AND am.amount_residual > 0
                    AND ap.status = 'posted'
                GROUP BY am.id, am.name, rp.name, am.amount_residual
                HAVING SUM(aml.balance) < 0
                ORDER BY am.invoice_date ASC
                LIMIT 1000;
            """)

        data = self.env.cr.fetchall()
        _logger.info(f"Fetched {len(data)} invoices with outstanding credits.")

        for invoice_id, invoice_number, customer_name, invoice_due, total_outstanding_credit in data:
            invoice_obj = self.env['account.move'].sudo().browse(invoice_id)

            if invoice_obj.invoice_has_outstanding:
                _logger.info(f"Invoice {invoice_number} has outstanding credits available for reconciliation.")
                outstanding_debit_credit = invoice_obj.invoice_outstanding_credits_debits_widget

                for entry in outstanding_debit_credit['content']:
                    lines = self.env['account.move.line'].sudo().browse(entry['id'])

                    if lines.reconciled:
                        _logger.info(f"Skipping already reconciled entry {entry['id']} for Invoice {invoice_number}.")
                        continue

                    receivable_lines = invoice_obj.line_ids.filtered(
                        lambda line: line.account_id == lines[0].account_id and not line.reconciled
                    )
                    lines += receivable_lines

                    try:
                        lines.reconcile()
                        _logger.info(f"Successfully reconciled Invoice {invoice_number}.")
                    except UserError as e:
                        _logger.error(f"Reconciliation failed for Invoice {invoice_number} due to: {e}")
                        pass

    def _auto_customer_reconciliation_payment(self):
        unpaid_partial_paid_bills = self.env['account.move'].sudo().search(
            [('state', '=', 'posted'), ('payment_state', 'in', ('partial', 'not_paid')),
             ('move_type', '=', 'out_invoice')], order='invoice_date asc')

        _logger.info("Starting auto-reconciliation for customer payments.")
        _logger.info(f"Found {len(unpaid_partial_paid_bills)} invoices with outstanding credits.")

        for bill in unpaid_partial_paid_bills:
            _logger.info(f"Processing Invoice {bill.name}")
            if bill.invoice_has_outstanding:
                outstanding_debit_credit = bill.invoice_outstanding_credits_debits_widget

                for entry in outstanding_debit_credit['content']:
                    lines = self.env['account.move.line'].sudo().browse(entry['id'])

                    if lines.reconciled:
                        continue
                    payable_lines = bill.line_ids.filtered(
                        lambda line: line.account_id == lines[0].account_id and not line.reconciled
                    )
                    lines += payable_lines
                    try:
                        lines.reconcile()
                        _logger.info(f"Successfully reconciled Invoice {bill.name}.")
                    except UserError:
                        pass