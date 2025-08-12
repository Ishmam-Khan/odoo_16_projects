from odoo import models, fields, api, _


class RequisitionMaster(models.Model):
    _inherit = 'requisition.master'

    def _get_default_operating_unit(self):
        ou = self.env.user.operating_unit_id
        return ou.id if ou.id else False

    operating_unit_id = fields.Many2one(
        related="employee_id.operating_unit_id", string="Employee Operating Unit"
    )

    requester_operating_unit = fields.Many2one(
        "operating.unit",
        string="Requesting Operating Unit",
        required=True,
        default=_get_default_operating_unit, tracking=True
    )
    warehouse_id = fields.Many2one('stock.warehouse', string='Warehouse', domain="[('company_id', '=', company_id), '|', ('operating_unit_id', '=', requester_operating_unit), ('operating_unit_id', '=', False)]")

    @api.onchange("master_requisition")
    def onchange_master_requisition(self):
        super(RequisitionMaster, self).onchange_master_requisition()
        if self.master_requisition:
            self.requester_operating_unit = self.master_requisition.requester_operating_unit.id

    # @api.onchange('budget_requisition_id')
    # def onchange_budget_requisition_id(self):
    #     super(RequisitionMaster, self).onchange_budget_requisition_id()
    #     if self.budget_requisition_id:
    #         self.requester_operating_unit = self.budget_requisition_id.id

    @api.onchange("employee_id")
    def onchange_employee_id(self):
        super(RequisitionMaster, self).onchange_employee_id()
        if not self.employee_id:
            self.requester_operating_unit = False
        self.requester_operating_unit = self.employee_id.operating_unit_id.id

    # @api.model
    # def create(self, vals):
    #     sequence = self.env["ir.sequence"].next_by_code("requisition.master") or "/"
    #     code = "BUD-" if vals.get('requisition_type') == 'budget' else 'REQ-'
    #     if vals.get("employee_id"):
    #         employee = self.env["hr.employee"].browse(vals["employee_id"])
    #         if vals.get('requester_operating_unit'):
    #             op_name = self.env["operating.unit"].browse(vals.get('requester_operating_unit')).name[:3].upper()
    #             code += op_name + "-"
    #         if vals.get('requester_department_id'):
    #             dept_name = self.env["hr.department"].browse(vals.get('requester_department_id')).name[:3].upper()
    #             code += dept_name + "-"
    #
    #     code += sequence
    #     vals["name"] = code
    #
    #     requisition = super(RequisitionMaster, self).create(vals)
    #     return requisition
