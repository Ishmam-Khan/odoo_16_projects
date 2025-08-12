# -*- coding: utf-8 -*-
# from odoo import http


# class CustomerQuotationReport(http.Controller):
#     @http.route('/customer_quotation_report/customer_quotation_report', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/customer_quotation_report/customer_quotation_report/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('customer_quotation_report.listing', {
#             'root': '/customer_quotation_report/customer_quotation_report',
#             'objects': http.request.env['customer_quotation_report.customer_quotation_report'].search([]),
#         })

#     @http.route('/customer_quotation_report/customer_quotation_report/objects/<model("customer_quotation_report.customer_quotation_report"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('customer_quotation_report.object', {
#             'object': obj
#         })
