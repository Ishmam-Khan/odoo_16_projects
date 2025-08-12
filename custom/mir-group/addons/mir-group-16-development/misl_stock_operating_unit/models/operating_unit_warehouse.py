# -*- coding: utf-8 -*-

from odoo import models, fields, api, _


class OperatingUnitWarehouse(models.Model):
    _inherit = 'operating.unit'
    _check_company_auto = True

    def _default_confirmation_mail_template(self):
        try:
            return self.env.ref('stock.mail_template_data_delivery_confirmation').id
        except ValueError:
            return False


    warehouse_id = fields.Many2one('stock.warehouse', 'Default Warehouse', store=True, ondelete='cascade', help='Default Warehouse ID', readonly=True)
    internal_transit_location_id = fields.Many2one(
        'stock.location', 'Internal Transit Location', ondelete="restrict", check_company=True, store=True,
        help="Technical field used for resupply routes between warehouses that belong to this company")
    stock_move_email_validation = fields.Boolean("Email Confirmation picking", default=False, store=True)
    stock_mail_confirmation_template_id = fields.Many2one('mail.template', string="Email Template confirmation picking",
        domain="[('model', '=', 'stock.picking')]",
        default=_default_confirmation_mail_template,
        help="Email sent to the customer once the order is done.")
    annual_inventory_month = fields.Selection([
        ('1', 'January'),
        ('2', 'February'),
        ('3', 'March'),
        ('4', 'April'),
        ('5', 'May'),
        ('6', 'June'),
        ('7', 'July'),
        ('8', 'August'),
        ('9', 'September'),
        ('10', 'October'),
        ('11', 'November'),
        ('12', 'December'),
    ], string='Annual Inventory Month',
        default='12',
        help="Annual inventory month for products not in a location with a cyclic inventory date. Set to no month if no automatic annual inventory.")
    annual_inventory_day = fields.Integer(
        string='Day of the month', default=31,
        help="""Day of the month when the annual inventory should occur. If zero or negative, then the first day of the month will be selected instead.
        If greater than the last day of a month, then the last day of the month will be selected instead.""")

    def _create_transit_location(self):
        '''Create a transit location with operating_unit being the given operating_unit. This is needed
           in case of resuply routes between warehouses belonging to the same operating unit, because
           we don't want to create accounting entries at that time.
        '''
        parent_location = self.env.ref('stock.stock_location_locations', raise_if_not_found=False)
        for rec in self:
            location = self.env['stock.location'].create({
                'name': _('Inter-warehouse transit'),
                'usage': 'transit',
                'location_id': parent_location and parent_location.id or False,
                'company_id': rec.company_id.id,
                'operating_unit_id': rec.id,
                'active': False
            })

            rec.write({'internal_transit_location_id': location.id})

            rec.partner_id.with_company(rec.company_id).write({
                'property_stock_customer': location.id,
                'property_stock_supplier': location.id,
            })

    def _create_inventory_loss_location(self):
        parent_location = self.env.ref('stock.stock_location_locations_virtual', raise_if_not_found=False)
        for rec in self:
            inventory_loss_location = self.env['stock.location'].create({
                'name': 'Inventory adjustment',
                'usage': 'inventory',
                'location_id': parent_location.id,
                'company_id': rec.company_id.id,
                'operating_unit_id': rec.id,
            })
            
    def _create_production_location(self):
        parent_location = self.env.ref('stock.stock_location_locations_virtual', raise_if_not_found=False)
        for rec in self:
            production_location = self.env['stock.location'].create({
                'name': 'Production',
                'usage': 'production',
                'location_id': parent_location.id,
                'company_id': rec.company_id.id,
                'operating_unit_id': rec.id,
            })

    def _create_scrap_location(self):
        parent_location = self.env.ref('stock.stock_location_locations_virtual', raise_if_not_found=False)
        for rec in self:
            scrap_location = self.env['stock.location'].create({
                'name': 'Scrap',
                'usage': 'inventory',
                'location_id': parent_location.id,
                'company_id': rec.company_id.id,
                'operating_unit_id': rec.id,
                'scrap_location': True,
            })

    def _create_scrap_sequence(self):
        scrap_vals = []
        for rec in self:
            scrap_vals.append({
                'name': '%s Sequence scrap' % rec.name,
                'code': 'stock.scrap',
                'company_id': rec.company_id.id,
                'operating_unit_id': rec.id,
                'prefix': 'SP/',
                'padding': 5,
                'number_next': 1,
                'number_increment': 1
            })
        if scrap_vals:
            self.env['ir.sequence'].create(scrap_vals)

    @api.model
    def create_missing_warehouse(self):
        """ This hook is used to add a warehouse on existing operating units
        when module misl_stock_operating_unit is installed.
        """
        operating_unit_ids  = self.env['operating.unit'].search([])
        operating_unit_with_warehouse = self.env['stock.warehouse'].with_context(active_test=False).search([]).mapped('operating_unit_id')
        operating_unit_without_warehouse = operating_unit_ids - operating_unit_with_warehouse
        for operating_unit in operating_unit_without_warehouse:
            wh_code = f'{operating_unit.name[:(5 - len(str(operating_unit.id)))]}{operating_unit.id}'
            obj = self.env['stock.warehouse'].search([('company_id', '=', operating_unit.company_id.id), ('partner_id', '=', operating_unit.partner_id.id), ('code', '=', wh_code)])
            if obj:
                obj.ensure_one()
                obj.operating_unit_id = operating_unit.id
                operating_unit.warehouse_id =  obj.id
            else:
                warehouse = self.env['stock.warehouse'].sudo().create({
                    'name': operating_unit.name,
                    'code': wh_code,
                    'company_id': operating_unit.company_id.id,
                    'operating_unit_id': operating_unit.id,
                    'partner_id': operating_unit.partner_id.id,
                })
                operating_unit.warehouse_id = warehouse.id


    @api.model
    def create_missing_transit_location(self):
        operating_unit_without_transit = self.env['operating.unit'].search([('internal_transit_location_id', '=', False)])
        operating_unit_without_transit._create_transit_location()

    # @api.model
    # def create_missing_inventory_loss_location(self):
    #     operating_unit_ids  = self.env['operating.unit'].search([])
    #     inventory_loss_product_template_field = self.env['ir.model.fields']._get('product.template', 'property_stock_inventory')
    #     operating_unit_having_property = self.env['ir.property'].sudo().search([('fields_id', '=', inventory_loss_product_template_field.id), ('res_id', '=', False)]).mapped('company_id')
    #     operating_unit_without_property = operating_unit_ids - operating_unit_having_property
    #     operating_unit_without_property._create_inventory_loss_location()
    #
    # @api.model
    # def create_missing_production_location(self):
    #     operating_unit_ids  = self.env['operating.unit'].search([])
    #     production_product_template_field = self.env['ir.model.fields']._get('product.template', 'property_stock_production')
    #     operating_unit_having_property = self.env['ir.property'].sudo().search([('fields_id', '=', production_product_template_field.id), ('res_id', '=', False)]).mapped('company_id')
    #     operating_unit_without_property = operating_unit_ids - operating_unit_having_property
    #     operating_unit_without_property._create_production_location()

    @api.model
    def create_missing_scrap_location(self):
        operating_unit_ids  = self.env['operating.unit'].search([])
        operating_unit_having_scrap_loc = self.env['stock.location'].search([('scrap_location', '=', True)]).mapped('operating_unit_id')
        operating_unit_without_property = operating_unit_ids - operating_unit_having_scrap_loc
        operating_unit_without_property._create_scrap_location()

    @api.model
    def create_missing_scrap_sequence(self):
        operating_unit_ids  = self.env['operating.unit'].search([])
        operating_unit_has_scrap_seq = self.env['ir.sequence'].search([('code', '=', 'stock.scrap')]).mapped('operating_unit_id')
        operating_unit_todo_sequence = operating_unit_ids - operating_unit_has_scrap_seq
        operating_unit_todo_sequence._create_scrap_sequence()

    def _create_per_operating_unit_locations(self):
        self.ensure_one()
        self._create_transit_location()
        self._create_inventory_loss_location()
        self._create_production_location()
        self._create_scrap_location()

    def _create_per_operating_unit_sequences(self):
        self.ensure_one()
        self._create_scrap_sequence()

    def _create_per_operating_unit_picking_types(self):
        self.ensure_one()

    def _create_per_operating_unit_rules(self):
        self.ensure_one()

    @api.model
    def create(self, vals):
        operating_unit = super(OperatingUnitWarehouse, self).create(vals)
        # operating_unit.sudo()._create_per_operating_unit_locations()
        # operating_unit.sudo()._create_per_operating_unit_sequences()
        # operating_unit.sudo()._create_per_operating_unit_picking_types()
        # operating_unit.sudo()._create_per_operating_unit_rules()

        if not self.env.context.get('no_warehouse'):
        
            wh_code = f'{operating_unit.name[:(5 - len(str(operating_unit.id)))]}{operating_unit.id}'

            warehouse = self.env['stock.warehouse'].sudo().create({
                'name': operating_unit.name,
                'code': self.env.context.get('default_code') or wh_code,
                'operating_unit_id': operating_unit.id,
                'company_id': operating_unit.company_id.id,
                'partner_id': operating_unit.partner_id.id
            })
            operating_unit.warehouse_id = warehouse.id

        return operating_unit
