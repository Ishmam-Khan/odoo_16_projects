from odoo import models, fields, api, _
from odoo.exceptions import UserError, ValidationError


class RequisitionMain(models.Model):
    _inherit = 'requisition.master'

    source_type = fields.Selection(selection_add=[('mrp', 'Manufacturing Order')])

    mo_id = fields.Many2one('mrp.production', string='Manufacturing Order')
    master_product_id = fields.Many2one('product.product', string='Manufacturing Product')
    requisition_type = fields.Selection(selection_add=[('manufacture', 'Manufacturing')], ondelete={'manufacture': 'set default'})
    create_mo = fields.Boolean(related='stage_id.create_mo')
    mrp_requisition_ids = fields.One2many('requisition.master', 'master_requisition',
                                          string='Manufacturing Requisitions',
                                          domain=[('requisition_type', '=', 'manufacture')])
    mrp_requisition_count = fields.Integer(compute='_compute_mrp_requisition', string='No of Manufacturing Requisition')
    mrp_ids = fields.One2many('mrp.production', 'requisition_id', string='Manufacturing Order Ids')
    mrp_count = fields.Integer(compute='_compute_mrp_number', string='Number Of Manufacturing Orders')

    def _compute_mrp_number(self):
        for requisition in self:
            requisition.mrp_count = len(requisition.mrp_ids)

    def _compute_mrp_requisition(self):
        for requisition in self:
            requisition.mrp_requisition_count = len(requisition.mrp_requisition_ids)

    @api.onchange('mo_id')
    def onchange_mo_id(self):
        for rec in self:
            if rec.requisition_type == 'use' and rec.source_type == 'mrp' and rec.item_type in ('product', 'service'):
                if rec.mo_id:
                    rec.master_product_id = rec.mo_id.product_id.id
                    line_dict_list = []
                    for line in rec.mo_id.move_raw_ids:
                        line_dict_list.append(
                            {
                                'product_id': line.product_id,
                                'product_uom_id': line.product_uom,
                                # 'budget_qty': line.product_uom_qty,
                                'requisition_id': rec.id,
                                'product_qty': line.product_uom_qty

                            }
                        )
                    rec.prod_serv_requisition_id = [(6, 0, [])]
                    rec.prod_serv_requisition_id = [(0, 0, dict_item) for dict_item in line_dict_list]
                else:
                    rec.prod_serv_requisition_id = [(6, 0, [])]
                    rec.mo_id = False

    @api.onchange('requisition_type', 'item_type')
    def onchange_type_id(self):
        super(RequisitionMain, self).onchange_type_id()
        if self.requisition_type == "manufacture":
            self.item_type = "product"


    @api.model
    def create(self, vals):
        # We generate a standard reference
        if vals.get('name', '/') == '/':
            requisition_type = vals.get('requisition_type')
            if requisition_type == 'manufacture':
                sequence = self.env["ir.sequence"].next_by_code("requisition.manufacture")

            else:
                sequence = '/'

            if sequence != '/':

                code = 'REQ-'

                if vals.get('requester_department_id'):
                    dept_name = self.env["hr.department"].browse(vals.get('requester_department_id')).name[:3].upper()
                    code += dept_name + "-"

                code += sequence
            else:
                code = sequence
            vals['name'] = code
        if vals.get('requisition_type') == 'manufacture' and not self.user_has_groups(
                'misl_requisition_mo.misl_requisition_manufacture'):
            raise UserError(_('You dont have access to create Manufacturing Requisition'))

        return super(RequisitionMain, self).create(vals)

