from odoo import api, fields, models, _
from odoo.exceptions import UserError


class AmmenmendWizard(models.TransientModel):
    _name = 'ammendmend.wizard'
    _description = 'Ammendmend Wizard'

    previous_amount = fields.Float(string='Previous Amount', help='Previous amount of PO Analytic Account')
    new_amount = fields.Float(string='New Amount', help='New Amount for the PO Analytic Account')

    @api.model
    def default_get(self, fields_list):
        res = super(AmmenmendWizard, self).default_get(fields_list)
        # Get the context passed from the calling method
        po_analytic_account_id = self.env.context.get('active_id')
        if po_analytic_account_id:
            po_analytic_account = self.env['po.analytic.account'].sudo().browse(po_analytic_account_id)
            res.update({
                'previous_amount': po_analytic_account.total_billing,
            })
        return res

    def button_confirm(self):
        if not self.new_amount:
            raise UserError(_("Please enter the New Amount"))

        po_analytic_account_id = self.env.context.get('active_id')

        if po_analytic_account_id:
            po_analytic_account = self.env['po.analytic.account'].sudo().browse(po_analytic_account_id)

            # Create amendment line
            self.env['ammendmend.line'].sudo().create({
                'from_amount': self.previous_amount,
                'to_amount': self.new_amount,
                'user_id': self.env.user.id,
                'po_analytic_account_id': po_analytic_account_id,
            })

            # Update the total_billing to the new amount
            po_analytic_account.total_billing = self.new_amount

