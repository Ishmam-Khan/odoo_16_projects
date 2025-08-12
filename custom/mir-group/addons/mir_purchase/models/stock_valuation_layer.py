from odoo import models, fields, api, _


class StockValuationLayer(models.Model):
    _inherit = 'stock.valuation.layer'

    # def _validate_accounting_entries(self):
    #     super()._validate_accounting_entries()
    #     adj_am_vals = []
    #     for svl in self:
    #         if not svl.with_company(svl.company_id).product_id.valuation == 'real_time':
    #             continue
    #         if svl.currency_id.is_zero(svl.value):
    #             continue
    #
    #         move = svl.stock_move_id
    #         if not move:
    #             move = svl.stock_valuation_layer_id.stock_move_id
    #
    #         if move and move._is_out() and move._is_returned(valued_type='out') and move.purchase_line_id:
    #             description = svl.description + ' ' + move.purchase_line_id.order_id.name + ' Return Adjustment'
    #             adj_am_vals += move.with_company(svl.company_id)._adj_account_entry_move(svl.quantity, description, svl.id,
    #                                                                              svl.value)
    #     if adj_am_vals:
    #         account_moves = self.env['account.move'].sudo().create(adj_am_vals)
    #         account_moves._post()
    #
    #     for svl in self:
    #         # Eventually reconcile together the invoice and valuation accounting entries on the stock interim accounts
    #         if svl.company_id.anglo_saxon_accounting:
    #             svl.stock_move_id._get_related_invoices()._stock_account_anglo_saxon_reconcile_valuation(product=svl.product_id)