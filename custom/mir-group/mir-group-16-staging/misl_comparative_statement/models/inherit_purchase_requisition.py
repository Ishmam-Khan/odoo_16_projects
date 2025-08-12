from dataclasses import field
from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError
import datetime
import pdb


class InheritPurchaseRequisition(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.requisition'

    cs_count = fields.Integer(
        compute='_compute_cs_number', string='Number of CS')
    cs_id = fields.One2many('comparative.statement', 'purchase_agreement_id', string='Comparative Statements',
                            states={'done': [('readonly', True)]})

    @api.depends('cs_id')
    def _compute_cs_number(self):
        for requisition in self:
            requisition.cs_count = len(requisition.cs_id)

    def create_rfq(self):
        for line in self.line_ids:
            for vendor in line.vendor:
                quotation_line_list = self.env['purchase.order'].search([('purchase_line_id', '=', line.id),
                                                                         ('partner_id', '=', vendor.id)])

                if not quotation_line_list:
                    rfq_list = self.env['purchase.order'].create({
                        'partner_id': vendor.id,
                        'requisition_id': self.id,
                        'custom_requisition_id': self.custom_requisition_id.id,
                        'purchase_line_id': line.id,
                        'picking_type_id': self.picking_type_id.id,
                        'order_line': [(0, 0, {
                                        'product_id': line.product_id.id,
                                        'purchase_agreement_line_id': line.id,
                                        'product_qty': line.product_qty,
                                        'price_unit': line.price_unit,
                                        'date_planned': line.schedule_date,
                                        'custom_requisition_line_id': line.custom_requisition_line_id.id})],
                    })

    def create_cs(self):
        for line in self.line_ids:
            existing_cs_list = self.env['comparative.statement'].search([
                ('purchase_agreement_id', '=', self.id),
                ('product_id', '=', line.product_id.id)])

            vendors_existing_cs = []
            for cs_vendor in existing_cs_list.quotation_line_ids.vendor:
                vendors_existing_cs.append(cs_vendor)

            if existing_cs_list:
                for vendor in line.vendor:
                    if vendor in vendors_existing_cs:
                        pass
                    else:
                        rfq_list = self.env['purchase.order'].search([
                            ('partner_id', '=', vendor.id),
                            ('purchase_line_id', '=', line.id)])

                        po_line_id = self.env['purchase.order.line'].search([
                            ('purchase_agreement_line_id', '=', line.id),
                            ('order_id', '=', rfq_list.id)])

                        if rfq_list:
                            self.env['quotation.lines'].create({
                                'cs_id': existing_cs_list.id,
                                'quotation_id': rfq_list.id,
                                'vendor': vendor.id,
                                'purchase_order_line_id': po_line_id.id,
                                'price_unit': po_line_id.price_unit,
                                'product_qty': po_line_id.product_qty,
                                'total_price': po_line_id.price_total,
                            })
                        else:
                            raise ValidationError(
                                'Please create RFQs to generate Comparative Statements!')
            else:
                new_rfq_list = []
                for vendor in line.vendor:
                    rfq_list = self.env['purchase.order'].search([
                        ('partner_id', '=', vendor.id),
                        ('purchase_line_id', '=', line.id)])

                    if rfq_list.id:
                        new_rfq_list.append(rfq_list)
                if new_rfq_list:
                    quotation_line_ids = []
                    for rfq in new_rfq_list:
                        po_line_id = self.env['purchase.order.line'].search([
                            ('purchase_agreement_line_id', '=', line.id),
                            ('order_id', '=', rfq.id)])
                        if po_line_id:
                            quotation_line_ids.append(
                                (0, 0, {
                                    'quotation_id': rfq.id,
                                    'vendor': rfq.partner_id.id,
                                    'price_unit': po_line_id.price_unit,
                                    'product_qty': po_line_id.product_qty,
                                    'total_price': po_line_id.price_total,
                                    'purchase_order_line_id': po_line_id.id
                                })
                            )
                    create_cs_for_rfq = self.env['comparative.statement'].create({
                        'requester': self.user_id.id,
                        'request_date': self.ordering_date,
                        'purchase_agreement_id': self.id,
                        'custom_requisition_id': self.custom_requisition_id.id,
                        'product_id': line.product_id.id,
                        'quotation_line_ids': quotation_line_ids,
                    })
                else:
                    raise ValidationError(
                        'Please create RFQs first to generate Comparative Statements!')

    @api.model
    def create(self, values):
        res = super(InheritPurchaseRequisition, self).create(values)
        res._check_vendors()
        return res

    def write(self, values):
        res = super(InheritPurchaseRequisition, self).write(values)
        self._check_vendors()
        return res

    def _check_vendors(self):
        # list of vendor list in lines
        vendors_list = [line.vendor.ids for line in self.line_ids]
        # extracting the lists into a single list
        vendors = []
        for vendor_list in vendors_list:
            vendors += vendor_list
        if len(vendors) < 1:
            raise ValidationError(
                'At least one vendor must be selected in the one of any lines')

    def download_cs(self):
        return self.env.ref('misl_comparative_statement.report_cs_requisition').report_action(self)

    def get_vendor_wise_report_lines(self,line_id):
        for rec in self:
            vendor_dict = {}
            vendor_dict_list = []
            all_cs_of_agreement = self.env['comparative.statement'].search([('purchase_agreement_id', '=', rec.id)])

            cs = [item for item in all_cs_of_agreement if item.product_id == line_id.product_id]

            for qtn_line in cs[0].quotation_line_ids:
                vendor_dict = {
                        'default_code': line_id.product_id.default_code,
                        'product_name':  line_id.product_id.name,
                        'qtn_no': qtn_line.quotation_id.name,
                        'supplier_name': qtn_line.vendor.name,
                        'qty_ordered': qtn_line.product_qty,
                        'rate': qtn_line.price_unit,
                        'unit': line_id.product_uom_id.name,
                        'currency': rec.currency_id.name,
                        'remarks': qtn_line.remarks,
                        
                    } 
                vendor_dict_list.append(vendor_dict)
            return vendor_dict_list


class InheritPurchaseRequisitionLine(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.requisition.line'

    vendor = fields.Many2many('res.partner', string="Vendors")
    purchase_ids = fields.Many2one('purchase.order', string='Purchase Orders')


class InheritPurchaseOrder(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.order'

    purchase_line_id = fields.Many2one('purchase.requisition.line', string='Purchase Requisition Line',
                                       ondelete='cascade')


class InheritPurchaseOrderLine(models.Model):
    _order = 'id desc'
    _inherit = 'purchase.order.line'

    purchase_agreement_line_id = fields.Many2one('purchase.requisition.line', string='Purchase Requisition Line',
                                                 ondelete='cascade')
