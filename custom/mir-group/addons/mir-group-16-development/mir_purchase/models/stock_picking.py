from odoo import models, fields, api, _


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    account_move_ids = fields.Many2many('account.move', compute='_compute_account_move_ids', store=True, copy=False,
                                        string='Stock Journal Entries')
    account_move_count = fields.Integer(string='No. of Stock Journal Entries', compute='_compute_account_move_count')
    vehicle_no = fields.Char(string="Vehicle Number")

    @api.depends('move_ids.account_move_ids')
    def _compute_account_move_ids(self):
        for picking in self:
            picking.account_move_ids = picking.move_ids.account_move_ids

    def _compute_account_move_count(self):
        for picking in self:
            picking.account_move_count = len(picking.account_move_ids)

    def action_account_move_view(self):
        self.ensure_one()
        result = self.env["ir.actions.actions"]._for_xml_id('account.action_move_journal_line')
        # override the context to get rid of the default filtering on operation type
        # choose the view_mode accordingly
        if not self.account_move_ids or len(self.account_move_ids) > 1:
            result['domain'] = [('id', 'in', self.account_move_ids.ids)]
        elif len(self.account_move_ids) == 1:
            res = self.env.ref('account.view_move_form', False)
            form_view = [(res and res.id or False, 'form')]
            result['views'] = form_view + [(state, view) for state, view in result.get('views', []) if view != 'form']
            result['res_id'] = self.account_move_ids.id
        return result
