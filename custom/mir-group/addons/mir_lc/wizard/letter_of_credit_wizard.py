from odoo import api, fields, models, _
from datetime import datetime, date, timedelta
import pytz
from odoo.tools.float_utils import float_round

class LetterCredit(models.Model):
    _inherit = 'letter.credit'
    _description = 'Inserted Name Get for Mir Lc Wizard report'

    def name_get(self):
        """Get default name"""
        res = [(rec.id, f"{rec.name} #{rec.lc_number}") for rec in self]

        return res

    @api.model
    def name_search(self, name, args=None, operator='ilike', limit=80):
        vals = self.search(['|', ('name', operator, name), ('lc_number', operator, name)])
        return vals.name_get()

class LcWizard(models.TransientModel):
    _name = 'lc.wizard'
    _description = 'LC Report Wizard'

    lc_data_id = fields.Many2one('letter.credit', string="Letter of Credits", domain=[('state', '=', 'done')])
    lc_number = fields.Char(related = "lc_data_id.lc_number", string="LC Number")

    country_origin = fields.Char(related = "lc_data_id.country_origin", string="Origin Country")
    margin_value = fields.Float(related = "lc_data_id.margin_value", string="Margin Value")

    unit_cost_record = fields.Float(related = "lc_data_id.unit_cost_record", domain=[('state', '=', 'purchase')])
    if not unit_cost_record:
        invoice_value = 0

    picking_id = fields.Many2one('stock.picking', string="Select Transfer Picking",
                                 domain="[('lc_id', '=', lc_data_id), '|', ('state', '=', 'done'), ('state', '=', 'current')]")
    picking_ids = fields.Many2many('stock.picking', string="LC wise Stock Picking",
                                   default=lambda self: self._default_pickings())
    move_ids_without_package = fields.One2many(related='picking_id.move_ids_without_package',
                                               string="Stock moves not in package")

    cost_material_debit = fields.Float(string="Cost Material Debit", compute="_compute_cost_material_debit",
                                       strore=True)
    cost_material_head_name = fields.Char(string="Heading of Costing")
    com_acc_head_name = fields.Char(string="Account Head Name of Costing")
    unit_costing_material = fields.Integer(string="Unit Costing of Materials")

    @api.depends('picking_id')
    def _compute_cost_material_debit(self):
        for rec in self:
            if rec.picking_id and rec.picking_id.account_move_count > 0:
                rec.cost_material_debit = sum(rec.picking_id.account_move_ids.line_ids.mapped('debit'))
                rec.com_acc_head_name = rec.picking_id.account_move_ids.line_ids[0]['account_id'].name
                rec.cost_material_head_name = rec.picking_id.account_move_ids.line_ids[0]['name']
                rec.unit_costing_material = rec.cost_material_debit / rec.move_ids_without_package[0].quantity_done if \
                rec.move_ids_without_package[0].quantity_done > 0 else 0

            else:
                rec.cost_material_debit = 0.0
                rec.cost_material_head_name = ''
                rec.unit_costing_material = 0
                rec.unit_costing_material = 0
            print(".......rec.cost_material_debit:", rec.cost_material_debit)

    # if picking_id.account_move_count != 0:
    #     cost_material_debit = picking_id.account_move_id.line_ids.debit

    # def _default_acc_get_data(self):
    #     acc_domain = [('parent.state', '=', 'posted'), ('parent.ref', 'in', self.picking_ids)]
    #     self.item_cost_id = self.env['account.move.line'].sudo().search(acc_domain)
    #     return self.item_cost_id

    # acc
    # line_ids = fields.Many2many(related='')

    @api.model
    def _default_pickings(self):
        """Select all warehouses by default."""
        return self.env["stock.picking"].search([('lc_id', '=', self.lc_data_id.id)])

    @api.onchange('lc_data_id')
    def onchange_lc_data_id(self):
        for rec in self:
            if rec.lc_data_id:
                rec.picking_ids = self.env["stock.picking"].search(
                    [('lc_id', '=', self.lc_data_id.id), ('state', '=', 'done')])
            else:
                rec.picking_ids = False

    # company_id = fields.Many2one("res.company", string="Company", required=True,default=lambda self: self.env.user.company_id)
    company_id = fields.Many2one("res.company", string="Company", required=True,default=lambda self: self.env.company)

    def get_lc_report_data(self):
        quantity_done = 0
        lc_data_list = []
        cost_data_list = []
        counter_list = []
        if not self.picking_ids and not self.move_ids_without_package:
            return {'lc_data_list': []}
        else:
            self.ensure_one()

        # acc_desc_name = item_costs.account_id
        # cost_material_debit = self.picking_id.account_move_id.line_ids.debit

        pick_dict = {}
        additional_cost_dict = {}
        counter_cost_dict = {}

        for pick in self.picking_ids:
            # for pick in self.picking_id:
            if self.picking_id and self.picking_id.id == pick.id:
                pick_dict = {
                    'picking_id': pick.id,
                    'vehicle_no': pick.vehicle_no,
                    'last_shipment_date': self.lc_data_id.last_shipment_date if self.lc_data_id.last_shipment_date else None
                }

                for av_line in pick.move_ids_without_package:
                    quantity_done = av_line.quantity_done

                    if self.unit_cost_record:
                        invoice_value = quantity_done * self.unit_cost_record
                    else:
                        invoice_value = 0

                    pick_dict.update({
                        'item_name': av_line.product_id.name if av_line.product_id else '',
                        'qty_done': quantity_done if quantity_done else 0,
                        'invoice_value': invoice_value,
                    })
                    lc_data_list.append(pick_dict)

                pick_dict.update({
                    'account_head_costing': self.com_acc_head_name,
                    'head_costing': self.cost_material_head_name,
                    'debit_amount': self.cost_material_debit,
                    'unit_cost_materials': self.unit_costing_material,
                })
                # cost_data_list.append(costing_dict)

                domain = [('cost_id.picking_ids', '=', pick.id)]
                landed_cost_ids = self.env['stock.landed.cost.lines'].sudo().search(domain)
                print(".....landed_cost_ids:", landed_cost_ids)

                sum_addition_all = sum(add_price_unit.price_unit for add_price_unit in landed_cost_ids)
                all_total_costs = sum_addition_all + self.cost_material_debit

                sum_additional_actual_all = sum(added_price_actual_unit.price_unit_actual for added_price_actual_unit in landed_cost_ids)

                product_counter = 0
                added_unit_cost__total = 0
                for additional in landed_cost_ids:
                    product_counter += 1

                    added_unit_cost = additional.price_unit / quantity_done if quantity_done > 0 else 0
                    added_unit_cost__total += added_unit_cost
                    additional_cost_dict = {
                        'name_description': additional.name if additional.name else '',
                        'added_cost_formatTotal': additional.price_unit if additional.price_unit else 0,
                        'sum_addition_all': sum_addition_all,

                        'added_actual_cost_formatTotal': additional.price_unit_actual if additional.price_unit_actual else 0,
                        'sum_additional_actual_all': sum_additional_actual_all if sum_additional_actual_all else 0,

                        'added_unit_cost': added_unit_cost,
                        # 'percent_added_cost': '', #need to update later(might be in report-xml)
                        'all_total_costs': all_total_costs
                    }
                    cost_data_list.append(additional_cost_dict)

                # counter dict & report-list
                counter_cost_dict.update({
                    'done_qty_picking_once': quantity_done,
                    'product_counter': product_counter,
                    'grand_cost_once': all_total_costs,
                    'added_unit_cost__total': added_unit_cost__total,
                })
                counter_list.append(counter_cost_dict)

                # print(".....product_counter", product_counter)

        return {
            'lc_data_list': lc_data_list,
            'cost_data_list': cost_data_list,
            'counter_list': counter_list,
        }

    def preview_pdf(self, report_type: str = "qweb-html"):
        report = self.env.ref("mir_lc.action_mir_lc_report")
        report.sudo().write({"report_type": report_type})
        data = self.get_lc_report_data()
        return report.report_action(self)

    def print_pdf(self):
        report = self.env.ref("mir_lc.action_mir_lc_report")
        report.sudo().write({"report_type": "qweb-pdf"})
        data = self.get_lc_report_data()
        return report.report_action(self)
