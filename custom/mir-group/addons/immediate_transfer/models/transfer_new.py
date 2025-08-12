from odoo import models, fields, api
from odoo.exceptions import UserError

class ImmediateTransfer(models.Model):
    _name = 'immediate.transfer'
    _description = 'Immediate Transfer via Stock Picking'
    _inherit = ['mail.thread', 'mail.activity.mixin']

    # name = fields.Char(string='Serial Number', required=True, default=lambda self: self.env['ir.sequence'].next_by_code('custom.transfer'))
    name = fields.Char(string='Serial No', required=True, readonly=True, default='New')
    location_source_id = fields.Many2one('stock.location', string='Source Location', required=True, domain=[('usage', '=', 'internal')])
    location_dest_id = fields.Many2one('stock.location', string='Destination Location', required=True, domain=[('usage', '=', 'internal')])
    company_id = fields.Many2one('res.company', string='Company', default=lambda self: self.env.company.id)
    # product_line_ids = fields.One2many('immediate.transfer.line', 'transfer_id', string='Products')
    picking_id = fields.Many2one('stock.picking', string='Stock Picking')
    state = fields.Selection([
        ('draft', 'Draft'),
        ('confirmed', 'Confirmed'),
        ('done', 'Done')
    ], string='Status', default='draft')

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if not vals.get('name') or vals['name'] == 'New':
                vals['name'] = self.env['ir.sequence'].next_by_code('custom.transfer', sequence_date=vals.get(
                    'date_order') or fields.Date.today())
        return super().create(vals_list)

    def action_open_picking(self):
        self.ensure_one()
        return {
            'name': 'Stock Picking',
            'type': 'ir.actions.act_window',
            'view_mode': 'form',
            'res_model': 'stock.picking',
            'res_id': self.picking_id.id,
            'target': 'current',
        }

    def action_confirm(self):
        for rec in self:
            if not rec.product_line_ids:
                raise UserError("Please add at least one product to transfer.")

            picking = self.env['stock.picking'].create({
                'picking_type_id': rec.location_source_id.warehouse_id.int_type_id.id,
                'location_id': rec.location_source_id.id,
                'location_dest_id': rec.location_dest_id.id,
                'origin': rec.name,
                'company_id': rec.company_id.id,
                'move_ids_without_package': [
                    (0, 0, {
                        'name': line.product_id.display_name,
                        'product_id': line.product_id.id,
                        'product_uom_qty': line.quantity,
                        'product_uom': line.product_id.uom_id.id,
                        'location_id': rec.location_source_id.id,
                        'location_dest_id': rec.location_dest_id.id,
                        'company_id': rec.company_id.id,
                        # 'company_id': rec.location_source_id.company_id.id,

                    }) for line in rec.product_line_ids
                ]
            })

            rec.picking_id = picking.id
            rec.state = 'confirmed'

    # 🟡 Post to chatter
    #         rec.message_post(
    #             body=f"Stock transfer initiated from <b>{rec.location_source_id.display_name}</b> to <b>{rec.location_dest_id.display_name}</b>.",
    #             subtype_xmlid="mail.mt_note"
    #         )
            rec.message_post(
                body=f"Transfer created by <b>{self.env.user.name}</b>: from <b>{rec.location_source_id.display_name}</b> to <b>{rec.location_dest_id.display_name}</b>.",
                message_type="notification"
            )

    def action_transfer(self):
        for rec in self:
            if rec.state != 'confirmed' or not rec.picking_id:
                raise UserError("Transfer must be confirmed first.")

            rec.picking_id.action_confirm()
            rec.picking_id.action_assign()
            rec.picking_id.button_validate()

            rec.state = 'done'


# class CustomTransferLine(models.Model):
#     _name = 'custom.transfer.line'
#     _description = 'Custom Transfer Line'
#
#     transfer_id = fields.Many2one('custom.transfer',string='Transfer')
#     product_id = fields.Many2one('product.product', string='Product')
#     uom_id = fields.Many2one('uom.uom', string='Unit of Measure', related='product_id.uom_id', store=True,
#                              readonly=True)
#     quantity = fields.Float(string='Quantity', required=True)