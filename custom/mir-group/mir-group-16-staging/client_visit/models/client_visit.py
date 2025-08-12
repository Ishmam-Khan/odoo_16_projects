from odoo import models, fields, api
from odoo.exceptions import ValidationError
import re


class ClientVisit(models.Model):
    _name = 'client.visit'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _description = 'Client Visit'
    _order = 'id desc'

    name = fields.Char(string='SL No.', required=True, copy=False, readonly=True, default='New')
    is_existing_customer = fields.Boolean(string='Existing Customer?')
    existing_client_id = fields.Many2one('res.partner', string='Existing Client',
                                         domain="[('company_id', '=', company_id)]")
    new_client_name = fields.Char(string='New Client Name')
    location = fields.Text(string='Location')
    client_address = fields.Text(string='Address')
    state_id = fields.Many2one('res.country.state', string='State')
    country_id = fields.Many2one('res.country', string='Country')
    # district = fields.Selection([('dhaka', 'Dhaka'), ('chattogram', 'Chattogram')], string='District')  # Configurable
    contact_person = fields.Char(string='Contact Person')
    contact_no = fields.Char(string='Contact No')
    email = fields.Char(string='Email')
    client_type = fields.Many2one(
        'client.visit.client.type',
        string='Type of Client', required=True
    )
    communication_type = fields.Many2one(
        'client.visit.communication.type',
        string='Type of Communication', required=True
    )
    entry_time = fields.Datetime(string='Entry Time')
    exit_time = fields.Datetime(string='Exit Time')
    purpose = fields.Many2one(
        'client.visit.purpose',
        string='Type of Purpose', required=True
    )
    user_id = fields.Many2one('res.users', string='Salesperson', default=lambda self: self.env.user)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    crm_lead_id = fields.Many2one('crm.lead', string="CRM Lead")

    @api.model
    def create(self, vals):
        if vals.get('name', 'New') == 'New':
            vals['name'] = self.env['ir.sequence'].next_by_code('client.visit') or 'New'
        return super(ClientVisit, self).create(vals)

    @api.model
    def create(self, vals):
        record = super(ClientVisit, self).create(vals)
        if record.purpose and record.purpose.generate_leads and not record.crm_lead_id:
            lead = self.env['crm.lead'].create({
                'name': f'Lead from Visit: {record.name}',
                'partner_id': record.existing_client_id.id,
                'company_id': record.company_id.id,
                'description': f'Auto-generated from client visit ({record.name})',
            })
            record.write({'crm_lead_id': lead.id})

        return record

    def write(self, vals):
        res = super(ClientVisit, self).write(vals)
        for record in self:
            if not record.crm_lead_id:
                purpose_id = vals.get('purpose_id')
                purpose = purpose_id and self.env['client.visit.purpose'].browse(purpose_id) or record.purpose
                if purpose and purpose.generate_leads:
                    lead = self.env['crm.lead'].create({
                        'name': f'Lead from Visit: {record.name}',
                        'partner_id': record.existing_client_id.id,
                        'company_id': record.existing_client_id.company_id.id,
                        'description': f'Auto-generated from client visit ({record.name})',
                    })
                    record.write({'crm_lead_id': lead.id})
        return res

    @api.constrains('contact_no')
    def _check_contact_no(self):
        for rec in self:
            if rec.contact_no and not re.match(r'^(\+?880|0)1[3-9]\d{8}$', rec.contact_no):
                raise ValidationError("Invalid Bangladeshi mobile number format")

    @api.constrains('email')
    def _check_email(self):
        for rec in self:
            if rec.email and not re.match(r"[^@\s]+@[^@\s]+\.[^@\s]+", rec.email):
                raise ValidationError("Invalid email format")

    @api.onchange('existing_client_id')
    def _onchange_existing_client_id(self):
        for rec in self:
            if rec.existing_client_id:
                addr = rec.existing_client_id
                rec.client_address = ', '.join(filter(None, [
                    addr.street,
                    addr.street2,
                    addr.city,
                    addr.zip,
                    addr.state_id.name,
                    addr.country_id.name,
                ]))
            else:
                rec.client_address = ''


class ClientVisitClientType(models.Model):
    _name = 'client.visit.client.type'
    _description = 'Client Visit - Client Type'

    name = fields.Char(string='Client Type', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


class ClientVisitDistrict(models.Model):
    _name = 'client.visit.district'
    _description = 'District'

    name = fields.Char(string='District Name', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


class ClientVisitCommunicationType(models.Model):
    _name = 'client.visit.communication.type'
    _description = 'Client Visit - Communication Type'

    name = fields.Char(string='Communication Type', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)


class ClientVisitPurpose(models.Model):
    _name = 'client.visit.purpose'
    _description = 'Client Visit - Purpose'

    name = fields.Char(string='Purpose', required=True)
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company)
    generate_leads = fields.Boolean(string="Generate Leads?")