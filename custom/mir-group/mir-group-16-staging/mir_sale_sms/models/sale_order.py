# -*- coding: utf-8 -*-
import threading

from odoo import models


class SaleOrder(models.Model):
    _inherit = "sale.order"

    def _sms_get_number_fields(self):
        """No phone or mobile field is available on ``sale.order`` model. Instead SMS will
        fallback on partner-based computation using ``_sms_get_partner_fields``."""

        return []

    def _sms_get_partner_fields(self):
        return ["partner_id"]

    def _send_confirmation_email(self):
        if (
            not getattr(threading.current_thread(), "testing", False)
            and not self.env.registry.in_test_mode()
        ):
            orders = self.filtered(
                lambda s: s.company_id.sales_sms_confirmation
                and s.state in ("sale", "done")
                and (s.partner_id.mobile or s.partner_id.phone)
            )

            for order in orders:
                # Sudo as the user has not always the right to read this sms template.
                template = order.company_id.sudo().sales_sms_confirmation_template_id
                order._message_sms_with_template(
                    template=template,
                    partner_ids=order.partner_id.ids,
                    put_in_queue=False,
                )

    def action_confirm(self):
        res = super(SaleOrder, self).action_confirm()
        self._send_confirmation_email()

        return res
