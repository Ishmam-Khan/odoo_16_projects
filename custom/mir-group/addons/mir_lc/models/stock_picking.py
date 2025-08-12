from odoo import _, fields, models
from odoo.exceptions import ValidationError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    lc_id = fields.Many2one(related="purchase_id.lc_id", invisible=True)

    def button_validate(self):
        if self.filtered(
            lambda picking: picking.lc_id and picking.lc_id.state != "done"
        ):
            raise ValidationError(_("L/C is not completed yet."))

        return super(StockPicking, self).button_validate()
