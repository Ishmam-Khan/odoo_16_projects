from odoo import _, api, fields, models


class FleetCompany(models.Model):
    _name = "fleet.company"
    _description = "Fleet Company"

    name = fields.Char(string="Name", size=100, required=True)
    code = fields.Char(string="Short Name", required=True, default=lambda s: _("New"))
    address = fields.Text(string="Address")
    phone = fields.Char(string="Phone")
    mobile = fields.Char(string="Mobile")
    email = fields.Char(string="Email")
    website = fields.Char(string="Website")
    company_id = fields.Many2one("res.company", string="Company")
    vehicle_ids = fields.One2many(
        "rental.vehicle", "fleet_company_id", string="Vehicles"
    )
    driver_ids = fields.One2many(
        "rental.vehicle.driver", "fleet_company_id", string="Drivers"
    )

    _sql_constraints = [
        (
            "name_unique",
            "unique(name)",
            "The name must be unique!",
        ),
        (
            "code_unique",
            "unique(code)",
            "The short name must be unique!",
        ),
    ]

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("code", _("New")) == _("New"):
                vals["code"] = self.env["ir.sequence"].next_by_code(
                    "fleet_company_code"
                ) or _("New")
        res = super(FleetCompany, self).create(vals_list)

        return res


class RentalVehicle(models.Model):
    _name = "rental.vehicle"
    _description = "Rental Vehicle"
    _order = "name"

    name = fields.Char(string="Name", required=True)
    driver_id = fields.Many2one("rental.vehicle.driver", string="Driver")
    driver_phone = fields.Char(
        related="driver_id.phone", readonly=False, string="Driver Phone"
    )
    fleet_company_id = fields.Many2one(
        "fleet.company", string="Fleet Company", required=True
    )

    _sql_constraints = [
        (
            "name_unique",
            "unique(name)",
            "The vehicle name must be unique!",
        ),
    ]


class RentalVehicleDriver(models.Model):
    _name = "rental.vehicle.driver"
    _description = "Rental Vehicle Driver"

    name = fields.Char(string="Name", required=True)
    phone = fields.Char(string="Driver Phone")
    fleet_company_id = fields.Many2one("fleet.company", string="Fleet Company")

    _sql_constraints = [
        (
            "phone_unique",
            "unique(phone,fleet_company_id)",
            "The driver phone must be unique per fleet company!",
        ),
    ]
