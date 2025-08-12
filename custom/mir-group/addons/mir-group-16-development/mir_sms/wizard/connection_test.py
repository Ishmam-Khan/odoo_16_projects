# -*- coding: utf-8 -*-

import logging
from datetime import datetime

from odoo import _, fields, models


_logger = logging.getLogger(__name__)

SSL_ENDPOINT = "https://smsplus.sslwireless.com"


class TestSMSGatewayConnection(models.TransientModel):
    _name = "test.sms.gateway.connection"
    _description = "Test SMS Gateway Connection"

    gateway_id = fields.Many2one("mir.sms.gateway", string="Gateway", readonly=True)
    message = fields.Char(string="SMS Body", default="Test SMS")
    phone_number = fields.Char(string="Phone Number", default="01")

    def send_sms(self):
        self.ensure_one()

        gateway = self.gateway_id
        payload = {
            "api_token": gateway.api_token,
            "sid": gateway.sid,
        }
        headers = {
            "Content-Type": "application/json",
            "Content-Length": str(len(payload)),  # Set the content type
            "accept": "application/json",
        }

        if gateway.service_provider == "ssl":
            sms = [
                {
                    "text": self.message,
                    "msisdn": self.phone_number,
                    "csms_id": self.csms_id_generator(),
                }
            ]
            payload["sms"] = sms
            base_url = f"{SSL_ENDPOINT}/api/v3/send-sms/dynamic"

            data = gateway.send_sms(payload, base_url, headers)
            STATUS_CODE = data.get("status_code", 5000)

            param = {
                "title": _("Success! 🟢" if STATUS_CODE == 200 else "Failed! 🔴"),
                "message": _(f"{data.get('error_message')} ({STATUS_CODE})"),
                "error_type": "success" if STATUS_CODE == 200 else "danger",
            }

            self.env["bus.bus"]._sendone(
                self.env.user.partner_id,
                "iap_notification" if STATUS_CODE == 200 else "simple_notification",
                param,
            )

            if STATUS_CODE == 200:
                _logger.info(
                    f"{gateway.name} Gateway Connection Test Success. SMS: {sms}"
                )
            else:
                _logger.error(
                    f"{gateway.name} Gateway Connection Test Failed with response: {data}"
                )

        return False

    def csms_id_generator(self):
        current_code = datetime.now().strftime("%y%m%d%H%M%S")
        sequence_code = self.env["ir.sequence"].next_by_code("mir_sms.csms_id")
        csms = f"{current_code}{sequence_code}"[:20]

        return csms
