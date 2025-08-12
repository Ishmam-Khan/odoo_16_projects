# -*- coding: utf-8 -*-
from odoo import api, fields, models


class ResUser(models.Model):
    _inherit = "res.users"

    operating_unit_id = fields.Many2one(
        "operating.unit",
        string="Default Operating Unit",
    )
    operating_unit_ids = fields.Many2many(
        "operating.unit",
        "operating_unit_users_rel",
        "user_id",
        "cid",
        string="Operating Units",
    )
    allowed_operating_unit_ids = fields.Binary(
        compute="_compute_allowed_operating_unit_ids",
        string="Allowed Operating Units",
        readonly=True,
    )

    @api.depends("operating_unit_ids")
    def _compute_allowed_operating_unit_ids(self):
        self.clear_caches()
        for rec in self:
            visited = set()
            # add default operating unit id to allowed operating unit ids
            self.dfs(visited, rec.operating_unit_id)

            # add operating_unit_ids to allowed operating unit ids
            for parent in rec.operating_unit_ids:
                self.dfs(visited, parent)
            # if rec.employee_id and rec.employee_id.operating_unit_id:
            #     visited.add(rec.employee_id.operating_unit_id.id)
            rec.sudo().allowed_operating_unit_ids = list(visited)

    def dfs(self, visited, parent):
        if parent.id not in visited:
            visited.add(parent.id)
            for child in parent.child_ids:
                self.dfs(visited, child)
