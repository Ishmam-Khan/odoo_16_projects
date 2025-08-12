# -*- coding: utf-8 -*-
# from odoo import http


# class MislEmployee(http.Controller):
#     @http.route('/misl_employee/misl_employee', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/misl_employee/misl_employee/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('misl_employee.listing', {
#             'root': '/misl_employee/misl_employee',
#             'objects': http.request.env['misl_employee.misl_employee'].search([]),
#         })

#     @http.route('/misl_employee/misl_employee/objects/<model("misl_employee.misl_employee"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('misl_employee.object', {
#             'object': obj
#         })
