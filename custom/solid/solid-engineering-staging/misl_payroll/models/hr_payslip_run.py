from odoo import api, fields, models


class HrPayslipRun(models.Model):
    _inherit = 'hr.payslip.run'

    def register_batch_payment(self):
        return {
            'name': "Payment Payslip",
            'type': 'ir.actions.act_window',
            'view_type': 'form',
            'view_mode': 'form',
            'res_model': 'payslip.payment.wizard',
            'view_id': self.env.ref('misl_payroll.view_payslip_payment_wizard_form').id,
            'target': 'new',
        }

    def batch_payslip_draft(self):
        for payslip in self.slip_ids:
            payslip.action_payslip_draft()

        self.write({'state': 'draft'})

