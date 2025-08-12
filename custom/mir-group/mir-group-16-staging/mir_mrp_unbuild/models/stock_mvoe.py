from odoo import models, fields, api, _
from odoo.tools import float_is_zero, float_round


class StockMove(models.Model):
    _inherit = 'stock.move'

    unbuild_source_move_id = fields.Many2one('stock.move', copy=False, string='Unbuild Source Move ID', readonly=True)

    def _unbuild_adj_account_entry_move(self, quantity, description, svl_id, svl_value):
        am_vals = []
        company_from = self._is_out() and self.mapped('move_line_ids.location_id.company_id') or False
        journal_id, acc_src, acc_dest, acc_valuation = self._get_accounting_data_for_valuation()

        if self._is_out() and self._is_returned(valued_type='out') and self.unbuild_source_move_id:
            svl_amount = -1 * svl_value
            source_svl_value = sum(self.unbuild_source_move_id.stock_valuation_layer_ids.mapped('value'))
            source_svl_unit_value = source_svl_value / sum(self.unbuild_source_move_id.stock_valuation_layer_ids.mapped('quantity'))
            qty_signed = self.product_uom._compute_quantity(quantity, self.unbuild_id.product_uom_id)
            original_value = source_svl_unit_value * qty_signed * -1
            original_value = float_round(original_value, precision_rounding=.00001, rounding_method='UP')
            price_difference = original_value - svl_amount
            debit_account_id = acc_src
            credit_account_id = self.product_id.categ_id.property_account_creditor_price_difference_categ.id
            if not float_is_zero(price_difference, .00001):
                new_vals = self.with_company(company_from).with_context(is_returned=True)._prepare_account_move_vals(credit_account_id, debit_account_id, journal_id, qty_signed, description, svl_id, price_difference)

                am_vals.append(new_vals)

        if self._is_in() and self._is_returned(valued_type='in') and self.unbuild_source_move_id:
            source_svl_unit_value = sum(self.unbuild_source_move_id.stock_valuation_layer_ids.mapped('value')) / sum(self.unbuild_source_move_id.stock_valuation_layer_ids.mapped('quantity'))
            qty_signed = self.product_uom._compute_quantity(quantity, self.unbuild_source_move_id.product_uom)
            original_value = source_svl_unit_value * qty_signed
            original_value = float_round(original_value, precision_rounding=.00001, rounding_method='UP')
            price_difference = original_value - svl_value
            debit_account_id = self.product_id.categ_id.property_account_creditor_price_difference_categ.id
            credit_account_id = acc_dest
            if not float_is_zero(price_difference, .00001):
                new_vals = self.with_company(company_from).with_context(is_returned=True)._prepare_account_move_vals(
                    credit_account_id, debit_account_id, journal_id, qty_signed, description, svl_id, price_difference)
                am_vals.append(new_vals)

        return am_vals

