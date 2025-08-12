# -*- coding: utf-8 -*-
# from odoo import http


# class MirReceipt(http.Controller):
#     @http.route('/mir_receipt/mir_receipt', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/mir_receipt/mir_receipt/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('mir_receipt.listing', {
#             'root': '/mir_receipt/mir_receipt',
#             'objects': http.request.env['mir_receipt.mir_receipt'].search([]),
#         })

#     @http.route('/mir_receipt/mir_receipt/objects/<model("mir_receipt.mir_receipt"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mir_receipt.object', {
#             'object': obj
#         })
