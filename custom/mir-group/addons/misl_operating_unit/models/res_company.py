from odoo import Command, api, fields, models


class Company(models.Model):
    _inherit = "res.company"

    company_type = fields.Selection(
        [("company", "Company"), ("joint_venture", "Joint Venture")],
        default="company",
        required=True,
        string="Type",
    )

    vat = fields.Char(related="partner_id.vat", string="VAT ID", readonly=False)
    tax = fields.Char(related="partner_id.tax", string="TAX ID", readonly=False)
    operating_unit_ids = fields.Many2many("operating.unit", string="Operating Units")
    joint_venture_ids = fields.Many2many(
        "res.company",
        "joint_venture_company_rel",
        "id",
        "company_id",
        string="Joint Ventures",
        context={"default_company_type": lambda s: s.company_type},
    )
    fax = fields.Char(string='Fax')

    @api.model_create_multi
    def create(self, vals_list):
        # add default favicon
        for vals in vals_list:
            if not vals.get('favicon'):
                vals['favicon'] = self._get_default_favicon()

        # create missing partners
        no_partner_vals_list = [
            vals
            for vals in vals_list
            if vals.get('name') and not vals.get('partner_id')
        ]
        if no_partner_vals_list:
            partners = self.env['res.partner'].create([
                {
                    "is_joint_venture": (self.company_type == "joint_venture"),
                    'name': vals['name'],
                    'is_company': True,
                    'image_1920': vals.get('logo'),
                    'email': vals.get('email'),
                    'phone': vals.get('phone'),
                    'website': vals.get('website'),
                    'vat': vals.get('vat'),
                    'country_id': vals.get('country_id'),
                }
                for vals in no_partner_vals_list
            ])
            # compute stored fields, for example address dependent fields
            partners.flush_model()
            for vals, partner in zip(no_partner_vals_list, partners):
                vals['partner_id'] = partner.id

        self.clear_caches()
        companies = super().create(vals_list)

        # The write is made on the user to set it automatically in the multi company group.
        if companies:
            self.env.user.write({
                'company_ids': [Command.link(company.id) for company in companies],
            })

        # Make sure that the selected currencies are enabled
        companies.currency_id.sudo().filtered(lambda c: not c.active).active = True

        return companies
