from odoo import models, fields, api, _


class StockMove(models.Model):
    _inherit = 'stock.move'

    # def _adj_account_entry_move(self, quantity, description, svl_id, cost):
    #     am_vals = []
    #     company_from = self._is_out() and self.mapped('move_line_ids.location_id.company_id') or False
    #     journal_id, acc_src, acc_dest, acc_valuation = self._get_accounting_data_for_valuation()
    #     debit_account_id = acc_src
    #     credit_account_id = self.product_id.categ_id.property_account_creditor_price_difference_categ.id
    #     svl_amount = -1 * cost
    #     if self.purchase_line_id:
    #         qty_signed = self.product_uom._compute_quantity(quantity, self.purchase_line_id.product_uom)
    #         original_value = self.purchase_line_id.price_unit * qty_signed * -1
    #         price_difference = original_value - svl_amount
    #
    #         new_vals = self.with_company(company_from).with_context(is_returned=True)._prepare_account_move_vals(credit_account_id,
    #                                                                                                       debit_account_id,
    #                                                                                                       journal_id, qty_signed,
    #                                                                                                       description,
    #                                                                                                       svl_id, price_difference)
    #         new_vals.update({'is_po_return_adjustment': True})
    #
    #         am_vals.append(new_vals)
    #
    #     return am_vals
