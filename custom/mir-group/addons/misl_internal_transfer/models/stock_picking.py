from odoo import api, fields, models
from odoo.osv import expression


class StockPicking(models.Model):
    _inherit = "stock.picking"

    def _domain_picking_type(self):
        domain = []
        if self.env.context.get('default_is_internal'):
            domain = [("code", "=", "internal")]
        return domain

    picking_type_id = fields.Many2one(domain=lambda self: self._domain_picking_type())
    # location_domain_ids = fields.Binary(compute='_compute_internal_location_ids')
    # location_id = fields.Many2one(domain="[('id', 'in', location_domain_ids)]")
    # location_dest_id = fields.Many2one(domain="[('id', 'in', location_domain_ids)]")
    #
    # @api.depends('picking_type_id')
    # def _compute_internal_location_ids(self):
    #     for rec in self:
    #         if rec.picking_type_id.code == 'internal':
    #             rec.location_domain_ids = self.env['stock.location'].search([('usage', '=', 'internal'),
    #                                                                          ('company_id', 'in', [self.company_id.id, False])]).ids
    #         else:
    #             rec.location_domain_ids = self.env['stock.location'].search([('company_id', 'in', [self.company_id.id, False])]).ids

