from odoo import fields, models


# from odoo.exceptions import UserError


class Equipment(models.Model):
    _name = "mir.equipment"
    _description = "Mir Equipment"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(string="Name", required=True)
    equipment_type_id = fields.Many2one(
        "equipment.type", string="Equipment Type", required=True
    )
    capacity = fields.Char(string="Capacity")
    pumping_rate = fields.Float(string="Pumping Rate")
    cylinder_diameter = fields.Float(string="Cylinder Diameter")
    company_id = fields.Many2one("res.company", string="Company", tracking=True)

    # Product Information
    partner_id = fields.Many2one("res.partner", string="Vendor", tracking=True)
    partner_ref = fields.Char(string="Vendor Reference", tracking=True)
    model = fields.Char(string="Model", tracking=True)
    serial_no = fields.Char(string="Serial No", tracking=True)
    cost = fields.Float(string="Cost", tracking=True)
    warranty = fields.Date(string="Warranty")

    note = fields.Text(string="Description", tracking=True)

    # config information
    consumption_location_id = fields.Many2one(
        "stock.location", string="Consumption Location", required=True, tracking=True
    )
    maintenance_location_id = fields.Many2one(
        "stock.location", string="Maintenance Location", required=True, tracking=True
    )
    consumption_account_id = fields.Many2one(
        "account.account",
        string="Consumption Account",
        required=True,
        domain="[('account_type', 'not in', ('asset_receivable', 'liability_payable', 'asset_cash', 'liability_credit_dard')), ('company_id', '=', current_company_id)]",
        tracking=True,
    )
    maintenance_account_id = fields.Many2one(
        "account.account",
        string="Maintenance Account",
        required=True,
        domain="[('account_type', 'not in', ('asset_receivable', 'liability_payable', 'asset_cash', 'liability_credit_dard')), ('company_id', '=', current_company_id)]",
        tracking=True,
    )

    # other informatinos
    productivity = fields.Float(string="Productivity", tracking=True)
    aggregate_bin = fields.Integer(string="Aggregate Bin")
    discharge_height = fields.Integer(string="Discharge Height")

    transformer = fields.Integer(string="Transformer", tracking=True)
    voltage = fields.Float(string="Voltage", tracking=True)


class EquipmentType(models.Model):
    _name = "equipment.type"
    _description = "Mir Equipment Type"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "id desc"

    name = fields.Char(string="Name", required=True)
