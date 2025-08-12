import json

import requests
from odoo import _, fields, models
from odoo.exceptions import ValidationError


SSL_ENDPOINT = "https://smsplus.sslwireless.com"


class MirSMSGateWay(models.Model):
    _name = "mir.sms.gateway"
    _description = "Mir SMS Gateway"
    _inherit = ["mail.thread"]
    _order = "id desc"

    name = fields.Char(
        required=True,
        string="Service Name",
        states={"active": [("readonly", True)]},
    )
    service_provider = fields.Selection(
        selection=[("ssl", "SSL Wireless")],
        required=True,
        default="ssl",
        help="Service Name",
        states={"active": [("readonly", True)]},
    )
    api_token = fields.Char(
        required=True,
        states={"active": [("readonly", True)]},
    )
    company_ids = fields.Many2many(
        comodel_name="res.company",
        string="Companies",
        states={"active": [("readonly", True)]},
        default=lambda self: self.env.company,
    )

    sid = fields.Char(
        string="SID",
        states={"active": [("readonly", True)]},
    )
    state = fields.Selection(
        selection=[("draft", "Draft"), ("active", "Active"), ("inactive", "Inactive")],
        default="draft",
        required=True,
        readonly=True,
    )

    _sql_constraints = [
        ("name_uniq", "unique (name)", "Name must be unique!"),
    ]

    def action_active(self):
        invalid_records = self.filtered(
            lambda rec: not all(
                [
                    rec.service_provider,
                    rec.api_token,
                    rec.sid,
                ]
            )
        )

        if invalid_records:
            raise ValidationError(
                "Missing required fields. Please fill all required fields"
            )

        for rec in self:
            domain = [
                ("service_provider", "=", rec.service_provider),
                ("state", "=", "active"),
            ]

            if self.company_ids:
                domain.append(("company_ids", "in", self.company_ids.ids))
            else:
                domain.append(("company_ids", "=", False))

            active_record = self.search(domain)

            if active_record:
                raise ValidationError(
                    _(f"Active Record Already Exist. {active_record.name}")
                )
            rec.state = "active"

    def action_inactive(self):
        invalid_records = self.filtered(lambda rec: rec.state != "active")

        if invalid_records:
            raise ValidationError("Only Active Records can be Inactive")

        for rec in self:
            rec.state = "inactive"

    def test_connection(self):
        self.ensure_one()

        view = self.env.ref("mir_sms.test_sms_gateway_connection_view")
        partner_id = self.env.user.partner_id
        wiz = self.env["test.sms.gateway.connection"].create(
            {
                "gateway_id": self.id,
                "message": f"{self.name} SMS Gateway: Ready to send SMS",
                "phone_number": partner_id.mobile or partner_id.phone,
            }
        )

        return {
            "name": _(f"Connection Test : {self.name} SMS Gateway"),
            "type": "ir.actions.act_window",
            "view_mode": "form",
            "res_model": "test.sms.gateway.connection",
            "views": [(view.id, "form")],
            "view_id": view.id,
            "target": "new",
            "res_id": wiz.id,
            "context": self.env.context,
        }

    def send_sms(self, payload, base_url, headers):
        self.ensure_one()

        payload = json.dumps(payload)
        results = requests.post(base_url, data=payload, headers=headers)
        data = results.json()

        return data
