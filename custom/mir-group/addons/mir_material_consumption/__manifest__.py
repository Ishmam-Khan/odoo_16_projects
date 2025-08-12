# -*- coding: utf-8 -*-
{
    "name": "Material Consumption",
    "summary": "Manage your material (fleet, equipment) consumption.",
    "description": """Manage your material (fleet, equipment) consumption.""",
    "author": "Mir Info Systems Ltd.",
    "website": "https://www.mirinfosys.com",
    "category": "Human Resources/Fleet",
    "version": "0.1",
    "depends": ["stock", "mir_stock", "mir_fleet"],
    # always loaded
    "data": [
        "security/material_consumption_groups.xml",
        "security/ir.model.access.csv",
        "security/material_consumption_security.xml",

        "data/material_consumption_name_sequence.xml",
        "data/equipment_type.xml",

        "views/menu_items.xml",
        "views/equipment_views.xml",
        "views/material_consumption.xml",
        "views/fleet_vehicle_views.xml",
    ],
    "sequence": 185,
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}
