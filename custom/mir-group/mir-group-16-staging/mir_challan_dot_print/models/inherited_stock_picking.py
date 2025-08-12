from datetime import datetime, timedelta

from num2words import num2words
from odoo import _, fields, models
from odoo.exceptions import UserError


class InheritedStockPicking(models.Model):
    _inherit = "stock.picking"

    printed_time = fields.Datetime()

    def dot_challan_print(self):
        self.ensure_one()

        if (
            not self.company_id.dot_challan_print
            or not self.company_id.dot_challan_template_id
        ):
            raise UserError(_("DOT Challan print is not enabled for this company."))
        report_action = self.company_id.dot_challan_template_id

        self.message_post(body=_(f"Dot Challan is Printed by {self.env.user.name}"))
        return report_action.report_action(self)

    def get_printed_time(self):
        if not self.printed_time:
            self.printed_time = datetime.now()
        printed_time = self.printed_time + timedelta(hours=6)

        return printed_time

    def compute_text(self, quantity_done):
        am = num2words(quantity_done, lang="en_IN")

        return am
