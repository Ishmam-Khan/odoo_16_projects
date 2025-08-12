# -*- coding: utf-8 -*-

import json
import logging
from datetime import datetime

import requests
from odoo import _, api, models


_logger = logging.getLogger(__name__)


DEFAULT_ENDPOINT = "https://iap-sms.odoo.com"
SSL_ENDPOINT = "https://smsplus.sslwireless.com"


# SSL GATEWAY STATUS CODE
SSL_STATUS_CODE = {
    200: "success",
    4001: "unauthorized",
    4002: "sid_not_permitted",
    4003: "ip_blacklisted",
    4004: "invalid_endpoint",
    4005: "invalid_request_format",
    4020: "invalid_csms",
    4022: "required_parameter_missing",
    4023: "duplicate csms",
    4025: "wrong_number_format",
    4026: "blocked_msisdn",
    4027: "msg_length_exceeded",
    4028: "invalid_msg_data",
    4029: "too_many_requests",
    4030: "limit_exceeded",
    4031: "tps_exceeded",
    5000: "server_error",
}


class SmsApi(models.AbstractModel):
    _inherit = "sms.api"
    _description = "SMS API"

    @api.model
    def _contact_iap(self, local_endpoint, params):
        gateway = self._get_ssl_gateway()

        if gateway:
            return self._contact_ssl(params, gateway)

        return super(SmsApi, self)._contact_iap(local_endpoint, params)

    @api.model
    def _contact_ssl(self, params, gateway):
        payload = {
            "api_token": gateway.api_token,
            "sid": gateway.sid,
        }

        sms = [
            {
                "text": p.get("content", ""),
                "msisdn": p.get("number", ""),
                "csms_id": str(p.get("res_id")),
            }

            for p in params.get("messages", [])
        ]
        payload["sms"] = sms
        base_url = f"{SSL_ENDPOINT}/api/v3/send-sms/dynamic"
        payload = json.dumps(payload)
        headers = {
            "Content-Type": "application/json",
            "Content-Length": str(len(payload)),  # Set the content type
            "accept": "application/json",
        }
        results = requests.post(base_url, data=payload, headers=headers)
        data = results.json()

        STATUS_CODE = data.get("status_code", 5000)

        STATE = SSL_STATUS_CODE.get(STATUS_CODE, "server_error")

        res = [
            {
                "res_id": p.get("res_id"),
                "state": STATE,
                "credit": 0,
            }

            for p in params.get("messages", [])
        ]

        if STATUS_CODE == 200:
            _logger.info(data)
        else:
            _logger.error(data)

        return res

    @api.model
    def _get_ssl_gateway(self):
        gateway = self.env["mir.sms.gateway"].search(
            [
                ("service_provider", "=", "ssl"),
                ("state", "=", "active"),
                "|",
                ("company_ids", "in", [self.env.company.id]),
                ("company_ids", "=", False),
            ]
        )

        if len(gateway) > 1:
            ssl_gateway = gateway.filtered(lambda r: r.company_ids)
            gateway = ssl_gateway if ssl_gateway else gateway[0]

        return gateway

    def _csms_id_generator(self):
        current_code = datetime.now().strftime("%y%m%d%H%M%S")
        sequence_code = self.env["ir.sequence"].next_by_code("mir_sms.csms_id")
        csms = f"{current_code}{sequence_code}"[:20]

        return csms

    @api.model
    def _get_sms_api_error_messages(self):
        """Returns a dict containing the error message to display for every known error 'state'
        resulting from the '_send_sms_batch' method.
        We prefer a dict instead of a message-per-error-state based method so we only call
        the 'get_credits_url' once, to avoid extra RPC calls."""

        res = super(SmsApi, self)._get_sms_api_error_messages()

        ssl_gateway_errors = {
            "unauthorized": _("Unauthorized: Invalid API Token."),
            "sid_not_permitted": _("Stakeholder or SID is not permitted to send SMS"),
            "ip_blacklisted": _("Client IP is backlisted in SSL API gateway."),
            "invalid_request_format": _("Invalid content type or is not valid json."),
        }

        res.update(ssl_gateway_errors)

        return res
