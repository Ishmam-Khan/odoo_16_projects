from odoo import fields, models


class FleetVehicle(models.Model):
    _inherit = "fleet.vehicle"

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

    # material consumption
    material_consumption_id = fields.One2many(
        "material.consumption", "ref_entity_id", string="Material Consumption"
    )
    fuel_consumption_count = fields.Integer(
        compute="_compute_consumption_count", string="Fuel Consumption Count"
    )
    repair_consumption_count = fields.Integer(
        compute="_compute_consumption_count", string="Repair Consumption Count"
    )

    def _get_odometer(self):
        MaterialConsumption = self.env["material.consumption"]

        for record in self:
            vehicle_odometer = MaterialConsumption.search(
                [("ref_entity_id", "=", "fleet.vehicle," + str(record.id))],
                limit=1,
                order="odometer_value desc",
            )

            if vehicle_odometer:
                record.odometer = vehicle_odometer.odometer_value
            else:
                record.odometer = 0

    def _compute_consumption_count(self):
        MaterialConsumption = self.env["material.consumption"]

        for record in self:
            record.fuel_consumption_count = MaterialConsumption.search_count(
                [
                    ("ref_entity_id", "=", f"fleet.vehicle,{record.id}"),
                    ("consumption_type", "=", "fuel"),
                ]
            )
            record.repair_consumption_count = MaterialConsumption.search_count(
                [
                    ("ref_entity_id", "=", f"fleet.vehicle,{record.id}"),
                    ("consumption_type", "=", "repair"),
                ]
            )
