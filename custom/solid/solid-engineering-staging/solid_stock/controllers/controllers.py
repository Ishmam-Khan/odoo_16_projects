# -*- coding: utf-8 -*-
# from odoo import http


# class SolidStock(http.Controller):
#     @http.route('/solid_stock/solid_stock', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/solid_stock/solid_stock/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('solid_stock.listing', {
#             'root': '/solid_stock/solid_stock',
#             'objects': http.request.env['solid_stock.solid_stock'].search([]),
#         })

#     @http.route('/solid_stock/solid_stock/objects/<model("solid_stock.solid_stock"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('solid_stock.object', {
#             'object': obj
#         })
