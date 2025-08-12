# -*- coding: utf-8 -*-
# from odoo import http


# class SolidSales(http.Controller):
#     @http.route('/solid_sales/solid_sales', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/solid_sales/solid_sales/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('solid_sales.listing', {
#             'root': '/solid_sales/solid_sales',
#             'objects': http.request.env['solid_sales.solid_sales'].search([]),
#         })

#     @http.route('/solid_sales/solid_sales/objects/<model("solid_sales.solid_sales"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('solid_sales.object', {
#             'object': obj
#         })
