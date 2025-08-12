from odoo import fields, models, api, _
from odoo.exceptions import ValidationError


class IrAttachment(models.Model):
    _inherit = 'ir.attachment'

    def unlink(self):
        if not self.env.user.has_group('solid_account.solid_attachment_deletion_group') and self.res_model in \
                ['account.move', 'account.payment', 'sale.order', 'purchase.order']:
            raise ValidationError(_('You can not delete an attachment.'))

        return super(IrAttachment, self).unlink()
