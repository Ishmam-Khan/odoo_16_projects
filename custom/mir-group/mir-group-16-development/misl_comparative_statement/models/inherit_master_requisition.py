from odoo import models, fields, api, _


class Requisition(models.Model):
    _inherit = 'requisition.master'

    procurement_ids = fields.One2many(
        "procurement.event",
        "requisition_id",
        string="Procurements",
        copy=False,
        readonly=False,
    )
    pr_count = fields.Integer(compute="_compute_pr_number", string="Number of Orders")

    def _compute_pr_number(self):
        for requisition in self:
            requisition.pr_count = len(requisition.procurement_ids)