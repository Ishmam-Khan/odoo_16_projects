# -*- coding: utf-8 -*-
# from odoo import http


# class MirChallanDotPrint(http.Controller):
#     @http.route('/mir_challan_dot_print/mir_challan_dot_print', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/mir_challan_dot_print/mir_challan_dot_print/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('mir_challan_dot_print.listing', {
#             'root': '/mir_challan_dot_print/mir_challan_dot_print',
#             'objects': http.request.env['mir_challan_dot_print.mir_challan_dot_print'].search([]),
#         })

#     @http.route('/mir_challan_dot_print/mir_challan_dot_print/objects/<model("mir_challan_dot_print.mir_challan_dot_print"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mir_challan_dot_print.object', {
#             'object': obj
#         })
