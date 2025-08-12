from odoo import api, fields, models, _


class ProductServiceRequisition(models.Model):
    _inherit = 'requisition.product.service'

    requester_operating_unit = fields.Many2one('operating.unit', related="requisition_id.requester_operating_unit",
                                               string='Requesting Operating Unit')


class ManpowerRequisition(models.Model):
    _inherit = 'requisition.manpower'

    requester_operating_unit = fields.Many2one('operating.unit', related="requisition_id.requester_operating_unit",
                                               string='Requester Operating Unit')


class MoneyRequisition(models.Model):
    """
    This model is responsible for money requisition related data and workflows.

    """
    _inherit = 'requisition.money'

    requester_operating_unit = fields.Many2one('operating.unit', related="requisition_id.requester_operating_unit",
                                               string='Requester Operating Unit')
