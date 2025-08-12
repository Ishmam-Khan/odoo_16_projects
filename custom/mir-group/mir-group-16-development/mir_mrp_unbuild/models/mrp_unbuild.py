from odoo import models, fields, api, _


class MrpUnbuild(models.Model):
    _inherit = 'mrp.unbuild'

    account_move_ids = fields.Many2many('account.move', string='Account Moves', compute='compute_account_move_ids',
                                        store=True, copy=False)
    account_move_count = fields.Integer(string='Account Move Count', compute='compute_account_move_count')

    @api.depends('consume_line_ids.account_move_ids', 'produce_line_ids.account_move_ids')
    def compute_account_move_ids(self):
        for uo in self:
            uo.account_move_ids = uo.consume_line_ids.account_move_ids | uo.produce_line_ids.account_move_ids

    def compute_account_move_count(self):
        for uo in self:
            uo.account_move_count = len(uo.account_move_ids)

    def _generate_move_from_existing_move(self, move, factor, location_id, location_dest_id):
        new_move = super()._generate_move_from_existing_move(move, factor, location_id, location_dest_id)

        new_move.write(
            {
                'unbuild_source_move_id': move.id
            }
        )

        return new_move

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
