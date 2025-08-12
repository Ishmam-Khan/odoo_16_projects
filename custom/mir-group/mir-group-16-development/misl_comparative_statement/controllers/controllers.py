# -*- coding: utf-8 -*-
# from odoo import http


# class /opt/projects/mirDevelopment/misl-products/mislComparativeStatement(http.Controller):
#     @http.route('//opt/projects/mir_development/misl-products/misl_comparative_statement//opt/projects/mir_development/misl-products/misl_comparative_statement', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('//opt/projects/mir_development/misl-products/misl_comparative_statement//opt/projects/mir_development/misl-products/misl_comparative_statement/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('/opt/projects/mir_development/misl-products/misl_comparative_statement.listing', {
#             'root': '//opt/projects/mir_development/misl-products/misl_comparative_statement//opt/projects/mir_development/misl-products/misl_comparative_statement',
#             'objects': http.request.env['/opt/projects/mir_development/misl-products/misl_comparative_statement./opt/projects/mir_development/misl-products/misl_comparative_statement'].search([]),
#         })

#     @http.route('//opt/projects/mir_development/misl-products/misl_comparative_statement//opt/projects/mir_development/misl-products/misl_comparative_statement/objects/<model("/opt/projects/mir_development/misl-products/misl_comparative_statement./opt/projects/mir_development/misl-products/misl_comparative_statement"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('/opt/projects/mir_development/misl-products/misl_comparative_statement.object', {
#             'object': obj
#         })
