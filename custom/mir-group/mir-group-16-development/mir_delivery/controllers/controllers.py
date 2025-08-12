# -*- coding: utf-8 -*-
# from odoo import http


# class MirDelivery(http.Controller):
#     @http.route('/mir_delivery/mir_delivery', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/mir_delivery/mir_delivery/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('mir_delivery.listing', {
#             'root': '/mir_delivery/mir_delivery',
#             'objects': http.request.env['mir_delivery.mir_delivery'].search([]),
#         })

#     @http.route('/mir_delivery/mir_delivery/objects/<model("mir_delivery.mir_delivery"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mir_delivery.object', {
#             'object': obj
#         })
