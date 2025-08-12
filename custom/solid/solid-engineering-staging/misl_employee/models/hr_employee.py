from odoo import fields, api, models, _
from odoo.osv import expression
from odoo.exceptions import ValidationError


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    signature = fields.Binary(string="Signature")
    is_payroll_manager = fields.Boolean(string="Is Payroll Manager?", default=False)
    is_payslip_approver = fields.Boolean(string="Is Payslip Approver?", default=False)

    @api.model
    def _name_search(self, name, args=None, operator='ilike', limit=100, name_get_uid=None):
        args = args or []
        domain = []
        if name:
            domain = ['|', ('name', operator, name), ('x_studio_employee_id', operator, name)]
        return self._search(expression.AND([domain, args]), limit=limit, access_rights_uid=name_get_uid)

    def name_get(self):
        res = []
        for record in self:
            res.append((record.id, '%s (%s)' % (record.name, record.x_studio_employee_id)))
        return res

    def write(self, vals):
        res = super(HrEmployee, self).write(vals)
        self.create_document_from_attachment()
        return res

    def create_document_from_attachment(self):
        document = self.env['documents.document']

        folder = self.env['documents.folder'].search([('name', '=', 'HR')])
        attachments = [
            (self.id_attachment_id, self.id_expiry_date),
            (self.passport_attachment_id, self.passport_expiry_date)
        ]

        for attachment, expiry_date in attachments:
            for att in attachment:
                document_vals = {
                    'name': att.name,
                    'owner_id': self.env.user.id,
                    'partner_id': self.address_home_id.id,
                    'folder_id': folder.id,
                    'attachment_id': att.id,
                    'expiry_date': expiry_date
                }
                duplicate_document = document.search([('attachment_id', '=', attachment.id)])
                if not duplicate_document:
                    document.create(document_vals)
