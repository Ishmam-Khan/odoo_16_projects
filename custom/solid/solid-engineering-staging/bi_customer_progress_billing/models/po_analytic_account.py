from odoo import api, fields, models, _


class PoAnalyticAccount(models.Model):
    _name = 'po.analytic.account'
    _description = 'Analytic Account for Solid Engineering'

    name = fields.Char(string='Name', requried=True, help='Name of the Analytic Account')
    partner_id = fields.Many2one('res.partner', string='Customer', help='Customer Name')
    date_of_work_order = fields.Date(string='Date of Work Order')
    total_billing = fields.Float(string='Total Billing', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    currency_id = fields.Many2one(related="company_id.currency_id", string="Currency")
    ref = fields.Char(string='Reference', help='Reference of the Analytic Account')
    ammendmend_line_ids = fields.One2many('ammendmend.line', 'po_analytic_account_id')
    status = fields.Selection([('draft', 'Draft'), ('confirm', 'Confirm')], string='Status', default='draft')

    def button_confirm(self):
        for rec in self:
            if rec.status == 'draft':
                rec.status = 'confirm'

    def button_ammenmend(self):
        return {
            'name': 'Ammenmend Wizard',
            'type': 'ir.actions.act_window',
            'res_model': 'ammendmend.wizard',
            'view_mode': 'form',
            'view_id': self.env.ref('bi_customer_progress_billing.view_ammendmend_wizard_form').id,
            'target': 'new',
            'context': {'active_id': self.id},
        }


class AmmendmendLine(models.Model):
    _name = 'ammendmend.line'
    _description = 'Ammendmend Line History'

    from_amount = fields.Float(string='Previous Amount')
    to_amount = fields.Float(string='New Amount')
    user_id = fields.Many2one('res.users', string='Responsible User')
    po_analytic_account_id = fields.Many2one('po.analytic.account')
