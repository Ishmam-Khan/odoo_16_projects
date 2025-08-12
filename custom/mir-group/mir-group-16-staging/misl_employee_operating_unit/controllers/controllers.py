# -*- coding: utf-8 -*-
# from odoo import http


# class /opt/projects/mirDevelopment/misl-products/evlEmployee(http.Controller):
#     @http.route('//opt/projects/mir_development/misl-products/evl_employee//opt/projects/mir_development/misl-products/evl_employee', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('//opt/projects/mir_development/misl-products/evl_employee//opt/projects/mir_development/misl-products/evl_employee/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('/opt/projects/mir_development/misl-products/evl_employee.listing', {
#             'root': '//opt/projects/mir_development/misl-products/evl_employee//opt/projects/mir_development/misl-products/evl_employee',
#             'objects': http.request.env['/opt/projects/mir_development/misl-products/evl_employee./opt/projects/mir_development/misl-products/evl_employee'].search([]),
#         })

#     @http.route('//opt/projects/mir_development/misl-products/evl_employee//opt/projects/mir_development/misl-products/evl_employee/objects/<model("/opt/projects/mir_development/misl-products/evl_employee./opt/projects/mir_development/misl-products/evl_employee"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('/opt/projects/mir_development/misl-products/evl_employee.object', {
#             'object': obj
#         })
