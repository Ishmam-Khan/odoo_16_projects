# -*- coding: utf-8 -*-

import logging

from odoo import fields, models


_logger = logging.getLogger(__name__)

ADDED_SSL_TO_SMS_STATE = {
    "unauthorized": "sms_acc",
    "sid_not_permitted": "sms_sid_not_permitted",
    "ip_blacklisted": "sms_ip_blacklisted",
    "invalid_endpoint": "sms_invalid_endpoint",
    "invalid_request_format": "sms_invalid_request_format",
    "invalid_csms": "sms_invalid_csms",
    "required_parameter_missing": "sms_required_parameter_missing",
    "duplicate_csms": "sms_duplicate",
    "blocked_msisdn": "sms_blacklist",
    "msg_length_exceeded": "sms_msg_length_exceeded",
    "invalid_msg_data": "sms_invalid_msg_data",
    "too_many_requests": "sms_too_many_requests",
    "limit_exceeded": "sms_limit_exceeded",
    "tps_exceeded": "sms_tps_exceeded",
}
# FAILURE TYPE ADDED FOR SSL WIRELESS GATEWAY
ADDED_FAILURE_TYPE = [
    ("sms_sid_not_permitted", "The SID/Stakeholder is not permitted"),
    ("sms_ip_blacklisted", "IP Blacklisted"),
    ("sms_invalid_endpoint", "End point Not Found"),
    ("sms_invalid_request_format", "Invalid Request Format"),
    ("sms_invalid_csms", "Invalid CSMS ID"),
    ("sms_required_parameter_missing", "Required Parameter Missing"),
    ("sms_msg_length_exceeded", "Message Length Exceeded"),
    ("sms_invalid_msg_data", "Invalid Message Data"),
    ("sms_too_many_requests", "Too Many Requests"),
    ("sms_limit_exceeded", "Max MSISDN Exceed For One Request"),
    ("sms_tps_exceeded", "TPS Exceeded"),
]


class SmsSms(models.Model):
    _inherit = "sms.sms"

    IAP_TO_SMS_STATE = {
        "success": "sent",
        "insufficient_credit": "sms_credit",
        "wrong_number_format": "sms_number_format",
        "server_error": "sms_server",
        "unregistered": "sms_acc",
    }
    #
    IAP_TO_SMS_STATE.update(ADDED_SSL_TO_SMS_STATE)

    failure_type = fields.Selection(selection_add=ADDED_FAILURE_TYPE)

class MailNotification(models.Model):
    _inherit = 'mail.notification'

    failure_type = fields.Selection(selection_add=ADDED_FAILURE_TYPE)
