# -*- coding: utf-8 -*-
# from odoo import http


# class SolidAccount(http.Controller):
#     @http.route('/solid_account/solid_account', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/solid_account/solid_account/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('solid_account.listing', {
#             'root': '/solid_account/solid_account',
#             'objects': http.request.env['solid_account.solid_account'].search([]),
#         })

#     @http.route('/solid_account/solid_account/objects/<model("solid_account.solid_account"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('solid_account.object', {
#             'object': obj
#         })
