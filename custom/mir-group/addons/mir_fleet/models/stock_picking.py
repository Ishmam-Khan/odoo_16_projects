from odoo import api, fields, models, _
from odoo.exceptions import UserError


class StockPicking(models.Model):
    _inherit = "stock.picking"

    is_rented = fields.Boolean(string="Is Rented?", default=False, states={"done": [("readonly", True)]})

    fleet_company_id = fields.Many2one("fleet.company", string="Fleet Provider Company",
                                       states={"done": [("readonly", True)]})
    fleet_vehicle_id = fields.Many2one(
        "fleet.vehicle",
        string="Vehicle",
        states={"done": [("readonly", True)]},
    )
    rental_vehicle_id = fields.Many2one(
        "rental.vehicle",
        string="Rental Vehicle",
        domain="[('fleet_company_id', '=', fleet_company_id)]", states={"done": [("readonly", True)]}
    )
    driver_id = fields.Many2one(
        "res.partner",
        domain="[('is_driver', '=', True)]",
        string="Fleet Driver",
        states={"done": [("readonly", True)]},
    )
    rental_vehicle_driver_id = fields.Many2one(
        "rental.vehicle.driver",
        string="Rental Vehicle Driver",
        domain="[('fleet_company_id', '=', fleet_company_id)]",
        states={"done": [("readonly", True)]}
    )

    fleet_company = fields.Char(
        string="Fleet Company", default=lambda s: s.env.company.name, states={"done": [("readonly", True)]}
    )
    fleet_vehicle = fields.Char(string="Fleet Vehicle", states={"done": [("readonly", True)]})
    driver_name = fields.Char(string="Driver Name", states={"done": [("readonly", True)]})
    driver_phone = fields.Char(string="Driver Phone", states={"done": [("readonly", True)]})

    @api.onchange("fleet_company_id")
    def _onchange_fleet_company_id(self):
        self.rental_vehicle_id = False

    @api.onchange(
        "is_rented",
        "fleet_company_id",
        "fleet_vehicle_id",
        "rental_vehicle_id",
    )
    def _onchange_fleet_info(self):
        if self.is_rented:
            self.fleet_company = self.fleet_company_id.name if self.fleet_company_id else False
            self.fleet_vehicle = self.rental_vehicle_id.name if self.rental_vehicle_id else False
            self.rental_vehicle_driver_id = self.rental_vehicle_id.driver_id if self.rental_vehicle_id else False
        else:
            self.fleet_company = self.env.company.name
            self.fleet_vehicle = self.fleet_vehicle_id.display_name if self.fleet_vehicle_id else False

    @api.onchange(
        "driver_id",
        "rental_vehicle_driver_id",
    )
    def _onchange_fleet_driver_info(self):
        if self.is_rented:
            self.driver_name = self.rental_vehicle_driver_id.name if self.rental_vehicle_driver_id else False
            self.driver_phone = self.rental_vehicle_driver_id.phone if self.rental_vehicle_driver_id else False
        else:
            self.driver_name = self.driver_id.name if self.driver_id else False
            self.driver_phone = (self.driver_id.mobile or self.driver_id.phone) if self.driver_id else False

    @api.constrains("state", "picking_type_id")
    def _check_delivery_state(self):
        invalid_records = self.filtered(lambda s: s.state == 'done' and not all([s.fleet_vehicle, s.driver_name]))
        if invalid_records and self.picking_type_id.code == 'outgoing':
            raise UserError(
                f'You cannot validate a delivery without filling the Fleet Information. Invalid delivery: {", ".join(x.name for x in invalid_records)}')
