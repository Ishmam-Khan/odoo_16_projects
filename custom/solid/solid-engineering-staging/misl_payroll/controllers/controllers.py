# -*- coding: utf-8 -*-
# from odoo import http


# class MislPayroll(http.Controller):
#     @http.route('/misl_payroll/misl_payroll', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/misl_payroll/misl_payroll/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('misl_payroll.listing', {
#             'root': '/misl_payroll/misl_payroll',
#             'objects': http.request.env['misl_payroll.misl_payroll'].search([]),
#         })

#     @http.route('/misl_payroll/misl_payroll/objects/<model("misl_payroll.misl_payroll"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('misl_payroll.object', {
#             'object': obj
#         })
