from .controllers import MirApi, decode_verify_token
from odoo import http, fields, _
import json
from odoo.exceptions import AccessError, UserError
from odoo.http import request
from odoo.addons.web.controllers.home import ensure_db
import logging
from datetime import datetime, timedelta

_logger = logging.getLogger(__name__)


class UserAPI(MirApi):
    @http.route('/api/user/sign_in', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    def api_sign_in(self, **post):
        ensure_db()
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception as e:
            return self._json_response(
                {'message': f'json data extraction error {e}'}, status=400)
        db = request_body.get('db')
        login = request_body.get('login')
        password = request_body.get('password')
        if not all((db, login, password)):
            return self._json_response(
                {'message': 'db, login and passwords must be filled'}, status=400)

        request.params['login_success'] = False
        uid = request.session.authenticate(db, login, password)
        user = request.env['res.users'].sudo().search([('id', '=', int(uid))])
        if not user:
            return self._json_response(
                {'message': 'Invalid credentials'}, status=400)

        request.params['login_success'] = True
        token_model = http.request.env['user.token']
        new_token = token_model.generate_jwt_token(user.id)
        companies = []
        warehouses = []
        com_ids = user._get_company_ids()
        for com in request.env['res.company'].sudo().search([("id", "in", com_ids)]):
            companies.append({
                "id": com.id,
                "name": com.name
            })
        for wh in user.warehouse_ids:
            warehouses.append({
                "id": wh.id,
                "name": wh.name
            })
        if not new_token.get("is_complete"):
            return self._json_response(data={"message": "Token Generation Error", "error": new_token.get("error")},
                                       status=400)

        else:
            user_cred = {
                "token": new_token.get("token"),
                "user_id": uid,
                "login": user.login,
                "companies": companies,
                "warehouse": warehouses
            }
        return self._json_response(
            {'message': 'Login successful', 'data': user_cred}, status=200)


class CustomersAPI(MirApi):
    @http.route('/api/customer', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_customers(self, company_id: int = None, **post):

        if not company_id:
            return self._json_response(
                {'message': 'Please provide a company id'}, status=400)

        customers = request.env['res.partner'].sudo().search(
            [('company_id', '=', int(company_id)), ('is_customer', '=', True)])
        if not customers:
            return self._json_response(data={"message": "No valid customer under this company"},
                                       status=400)
        resp = []
        for cs in customers:
            resp.append({
                'id': cs.id,
                'name': cs.name or "",
                'address': f"{cs.street or ''} {cs.street2 or ''}" if cs.street else "",
                'mobile': cs.mobile or "",
                'phone': cs.phone or "",
                'email': cs.email or "",
            })

        return self._json_response(
            {'message': 'Customer data successfully fetch', 'data': resp}, status=200)


class DeliveryScheduleAPI(MirApi):
    @http.route('/api/get_all_delivery_schedule', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_delivery_schedules(self, company_id: int = None, **post):
        user_id = request.env.user
        if not company_id:
            return self._json_response(
                {'message': 'Please provide a company id'}, status=400)

        schedules = request.env['delivery.schedule'].sudo().search(
            [('company_id', '=', int(company_id))])

        if not schedules:
            return self._json_response(
                data={"message": "No delivery schedule under this company and user"}, status=400)

        schedule_resp = []
        pumping_status = {"with": "With Pump", "non": "Non Pump"}
        product_type = {"with": "With Product", "non": "Non Product"}
        transport_mode = {"customer": "Party Carrying (Road)", "pcriver": "Party Carrying (River)",
                          "company": "Company Carrying (Road)", "ccriver": "Company Carrying (River)"}
        deliver_status = {"new": "New",
                          "done": "Delivery Done", "cancelled": "Cancelled"}
        delivery_time_dict = {"day": "Day", "night": "Night"}
        for sch in schedules:
            schedule_resp.append({
                'id': sch.id,
                'user_id': sch.user_id.name,
                'name': sch.name or "",
                'delivery_date': str(sch.delivery_date or ""),
                'delivery_time': delivery_time_dict.get(sch.delivery_time) or "",
                'partner_id': sch.partner_id.id if sch.partner_id else None,
                'partner_name': sch.partner_id.name if sch.partner_id else "",
                'sale_order_id': sch.sale_order_id.id if sch.sale_order_id else None,
                'sale_order_name': sch.sale_order_id.name if sch.sale_order_id else "",
                'warehouse_id': sch.warehouse_id.id if sch.warehouse_id else None,
                'warehouse_name': sch.warehouse_id.name if sch.warehouse_id else "",
                'delivery_address': sch.delivery_address or "",
                'vehicle_details': sch.vehicle_details or "",
                'note': sch.note or "",
                'state': deliver_status.get(sch.state) or "",
                'pumping_status': pumping_status.get(sch.pumping_status) or "",
                'display_products': sch.display_products or "",
                'display_uoms': sch.display_uoms or "",
                'display_boms': sch.display_boms or "",
                'display_scheduled_qtys': sch.display_scheduled_qtys or "",
                'product_type': product_type.get(sch.product_type) or "",
                'transport_mode': transport_mode.get(sch.transport_mode) or ""
            })

        return self._json_response(
            {'message': 'Delivery schedule successfully fetched', 'data': schedule_resp}, status=200)

    @http.route('/api/get_delivery_schedule_by_id', type='http', cors='*', auth='public', csrf=False,
                methods=['GET'])
    @decode_verify_token
    def api_get_delivery_schedule_by_id(self, schedule_id: int = None, company_id: int = None, **post):
        user_id = request.env.user

        if not schedule_id or not company_id:
            return self._json_response(
                {'message': 'Please provide both delivery schedule ID and company ID'}, status=400)

        schedule = request.env['delivery.schedule'].sudo().search([
            ('id', '=', int(schedule_id)),
            ('company_id', '=', int(company_id))
        ], limit=1)

        if not schedule:
            return self._json_response(
                data={"message": "No delivery schedule found for this ID under the given company"}, status=404)

        lines = []
        for line in schedule.product_line_ids:
            lines.append({
                'product_id': line.product_id.id,
                'product_name': line.product_id.display_name,
                'uom_id': line.uom_id.id if line.uom_id else None,
                'uom_name': line.uom_id.name if line.uom_id else None,
                'available_qty': line.available_qty,
                'scheduled_qty': line.scheduled_qty,
                'bom_id': line.bom_id.id if line.bom_id else None,
                'bom_name': line.bom_id.display_name if line.bom_id else None,
            })

        schedule_data = {
            'id': schedule.id,
            'user_id': schedule.user_id.name,
            'name': schedule.name or "",
            'delivery_date': str(schedule.delivery_date or ""),
            'delivery_time': schedule.delivery_time or "",
            'partner_id': schedule.partner_id.id if schedule.partner_id else None,
            'partner_name': schedule.partner_id.name if schedule.partner_id else "",
            'sale_order_id': schedule.sale_order_id.id if schedule.sale_order_id else None,
            'sale_order_name': schedule.sale_order_id.name if schedule.sale_order_id else "",
            'warehouse_id': schedule.warehouse_id.id if schedule.warehouse_id else None,
            'warehouse_name': schedule.warehouse_id.name if schedule.warehouse_id else "",
            'delivery_address': schedule.delivery_address or "",
            'vehicle_details': schedule.vehicle_details or "",
            'note': schedule.note or "",
            'state': schedule.state or "",
            'pumping_status': schedule.pumping_status or "",
            'product_type': schedule.product_type or "",
            'transport_mode': schedule.transport_mode or "",
            'product_line_ids': lines
        }

        return self._json_response(
            {'message': 'Delivery schedule fetched successfully', 'data': schedule_data}, status=200)

    @http.route('/api/delivery_schedule', type='http', auth='public', cors='*', csrf=False, methods=['GET'])
    @decode_verify_token
    def get_delivery_schedule_details(self, company_id: int = None, **post):
        if not company_id:
            return self._json_response({'message': 'Please provide a company ID'}, status=400)

        pumping_status = [
            {'name': 'With Pump', 'value': 'with'},
            {'name': 'Non Pump', 'value': 'non'}
        ]
        product_type = [
            {'name': 'By Bag', 'value': 'bag'},
            {'name': 'In Bulk', 'value': 'bulk'}
        ]
        transport_mode = [
            {'name': 'Party Carrying (Road)', 'value': 'customer'},
            {'name': 'Party Carrying (River)', 'value': 'pcriver'},
            {'name': 'Company Carrying (Road)', 'value': 'company'},
            {'name': 'Company Carrying (River)', 'value': 'ccriver'}
        ]
        delivery_time = [
            {'name': 'Day', 'value': 'day'},
            {'name': 'Night', 'value': 'night'}
        ]
        states = [
            {'name': 'New', 'value': 'new'},
            {'name': 'Delivery Done', 'value': 'done'},
            {'name': 'Cancelled', 'value': 'cancel'}
        ]

        warehouses = request.env['stock.warehouse'].sudo().search([('company_id', '=', int(company_id))])
        warehouse_list = [{'id': wh.id, 'name': wh.name} for wh in warehouses]

        schedules = request.env['delivery.schedule'].sudo().search([('company_id', '=', int(company_id))])
        results = []

        # for sch in schedules:
        #     lines = []
        #     for line in sch.product_line_ids:
        #         lines.append({
        #             'product_id': line.product_id.id,
        #             'product_name': line.product_id.display_name,
        #             'uom_id': line.uom_id.id if line.uom_id else None,
        #             'uom_name': line.uom_id.name if line.uom_id else None,
        #             'available_qty': line.available_qty,
        #             'scheduled_qty': line.scheduled_qty,
        #             'bom_id': line.bom_id.id if line.bom_id else None,
        #             'bom_name': line.bom_id.display_name if line.bom_id else None,
        #         })
        #
        #     results.append({
        #         'id': sch.id,
        #         'name': sch.name,
        #         'delivery_date': sch.delivery_date.strftime('%Y-%m-%d') if sch.delivery_date else '',
        #         'delivery_time': sch.delivery_time,
        #         'partner_id': sch.partner_id.id,
        #         'partner_name': sch.partner_id.name,
        #         'sale_order_id': sch.sale_order_id.id if sch.sale_order_id else None,
        #         'warehouse_id': sch.warehouse_id.id if sch.warehouse_id else None,
        #         'warehouse_name': sch.warehouse_id.name if sch.warehouse_id else None,
        #         'delivery_address': sch.delivery_address,
        #         'vehicle_details': sch.vehicle_details,
        #         'note': sch.note,
        #         'state': sch.state,
        #         'pumping_status': sch.pumping_status,
        #         'product_type': sch.product_type,
        #         'transport_mode': sch.transport_mode,
        #         'display_products': sch.display_products,
        #         'display_uoms': sch.display_uoms,
        #         'display_boms': sch.display_boms,
        #         'display_scheduled_qtys': sch.display_scheduled_qtys,
        #         'product_line_ids': lines
        #     })

        return self._json_response({
            'message': 'Delivery Schedules fetched successfully',
            'data': {
                'pumping_status': pumping_status,
                'product_type': product_type,
                'transport_mode': transport_mode,
                'delivery_time': delivery_time,
                'states': states,
                'warehouses': warehouse_list
            }
        }, status=200)

    @http.route('/api/delivery_schedule_create', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    @decode_verify_token
    def api_create_delivery_schedule(self, company_id: int = None, **post):
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception:
            return self._json_response({'message': 'JSON data extraction error'}, status=400)

        if not company_id:
            return self._json_response({'message': 'Please provide company_id in the query params'}, status=400)

        sale_order_id = request_body.get('sale_order_id')
        schedule_vals = {
            'company_id': int(company_id),
            'note': request_body.get('note', ''),
            'user_id': request.env.user.id,
            'responsible_person_id': request.env.user.partner_id.id,
            'name': 'New'
        }
        line_vals = []

        try:
            base_fields = ('partner_id', 'delivery_address', 'delivery_date', 'delivery_time')
            if not all(field in request_body for field in base_fields):
                return self._json_response({'message': f'Missing base fields: {base_fields}'}, status=400)
            if sale_order_id:
                sale_order = request.env['sale.order'].sudo().browse(int(sale_order_id))
                if not sale_order.exists():
                    return self._json_response({'message': 'Invalid Sale Order ID'}, status=404)

                schedule_vals.update({
                    'partner_id': sale_order.partner_id.id,
                    'delivery_address': request_body.get('delivery_address',
                                                         sale_order.partner_shipping_id.contact_address),
                    'delivery_date': request_body.get('delivery_date') if request_body.get(
                        'delivery_date') else fields.Date.today(),
                    'delivery_time': request_body.get('delivery_time', 'day'),
                    'sale_order_id': sale_order.id,
                    'product_type': sale_order.product_type,
                    'transport_mode': sale_order.transport_mode,
                    'pumping_status': sale_order.pumping_status,
                    'warehouse_id': sale_order.warehouse_id.id,
                })
                products = request_body.get('products', [])
                req_product_fields = ('line_id', 'scheduled_qty')
                line_obj = http.request.env['sale.order.line'].sudo()
                for prod in products:
                    if not all(f in prod for f in req_product_fields):
                        return self._json_response({
                            'message': f'Missing product fields: {req_product_fields} in {prod}'}, status=400)
                    line = line_obj.search([('id', '=', int(prod.get('line_id')))])
                    line_vals.append((0, 0, {
                        'product_id': line.product_id.id,
                        'scheduled_qty': prod['scheduled_qty'],
                        'bom_id': line.auto_mo_bom_id.id if line.auto_mo_bom_id else None,
                        'available_qty': line.product_uom_qty - line.qty_delivered,
                    }))

            else:
                extra_fields = ('product_type', 'transport_mode', 'pumping_status', 'products')
                if not all(field in request_body for field in extra_fields):
                    return self._json_response({'message': f'Missing required fields: {extra_fields}'}, status=400)

                schedule_vals.update({
                    'partner_id': int(request_body.get('partner_id')),
                    'delivery_address': request_body.get('delivery_address'),
                    'delivery_date': request_body.get('delivery_date'),
                    'delivery_time': request_body.get('delivery_time'),
                    'product_type': request_body.get('product_type'),
                    'transport_mode': request_body.get('transport_mode'),
                    'pumping_status': request_body.get('pumping_status'),
                })

                products = request_body.get('products', [])
                req_product_fields = ('product_id', 'scheduled_qty')
                for prod in products:
                    if not all(f in prod for f in req_product_fields):
                        return self._json_response({
                            'message': f'Missing product fields: {req_product_fields} in {prod}'}, status=400)
                    line_vals.append((0, 0, {
                        'product_id': prod['product_id'],
                        'scheduled_qty': prod['scheduled_qty'],
                        'bom_id': prod.get('bom_id'),
                        'available_qty': prod.get('available_qty', 0),
                    }))

            schedule = request.env['delivery.schedule'].sudo().create({
                **schedule_vals,
                'product_line_ids': line_vals,
            })

            return self._json_response({
                'message': 'Successfully created delivery schedule',
                'data': {'schedule_id': schedule.id}
            }, status=200)

        except Exception as e:
            return self._json_response({
                'message': f'Delivery schedule creation error: {str(e)}'
            }, status=400)


class ProductsAPI(MirApi):
    @http.route('/api/product', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_products(self, company_id: int = None, **post):

        if not company_id:
            return self._json_response(
                {'message': 'Please provide a company id'}, status=400)
        products = request.env['product.product'].sudo().search(
            [('company_id', '=', int(company_id)), ('sale_ok', '=', True)])
        if not products:
            return self._json_response(data={"message": "No valid products under this company"},
                                       status=400)
        prod_resp = []

        for prod in products:
            boms = []
            uoms = []
            bom_ids = request.env['mrp.bom'].sudo().search([('product_id', '=', prod.id)])
            uom_ids = request.env['uom.uom'].sudo().search(
                [('category_id', '=', prod.product_tmpl_id.uom_id.category_id.id)])
            for bom in bom_ids:
                boms.append({
                    'id': bom.id,
                    'code': bom.code or "",
                    'quantity': bom.product_qty or 0,
                })
            for uom in uom_ids:
                uoms.append({
                    'id': uom.id,
                    'name': uom.display_name,
                })

            prod_resp.append({
                'id': prod.id,
                'available_qty': prod.qty_available or 0.0,
                'name': prod.display_name or "",
                'category': prod.categ_id.name or "",
                'price': prod.lst_price or 0.0,
                'boms': boms,
                'default_uom_id': prod.uom_id.id or 0,
                'uoms': uoms
            })

        return self._json_response(
            {'message': 'Product successful fetch', 'data': prod_resp}, status=200)


class SOAPI(MirApi):

    @http.route('/api/get_all_so', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_SO(self, company_id: int = None, customer_id: int = None, **post):
        user_id = request.env.user
        if not company_id:
            return self._json_response(
                {'message': 'Please provide a company id'}, status=400)
        if not customer_id:
            sale_orders = request.env['sale.order'].sudo().search(
                [('company_id', '=', int(company_id)), ('state', '=', 'sale')], order='id desc')
        else:
            sale_orders = request.env['sale.order'].sudo().search(
                [('company_id', '=', int(company_id)), ('partner_id', '=', int(customer_id)), ('state', '=', 'sale')], order='id desc')
        if not sale_orders:
            return self._json_response(data={"message": "No sales order under this company and user"},
                                       status=400)
        so_resp = []
        so_selection = {
            'draft': 'Quotation',
            'sent': 'Quotation Sent',
            'sale': 'Sales Order',
            'done': 'Locked',
            'cancel': 'Cancelled',
            'sm_approved': 'Sales Admin Approved',
            'sh_approved': 'Sales Head Approved',
        }
        transport_mode = {
            'customer': 'Party Carrying (Road)',
            'pcriver': 'Party Carrying (River)',
            'company': 'Company Carrying (Road)',
            'ccriver': 'Company Carrying (River)'
        }
        for so in sale_orders:
            so_resp.append({
                'id': so.id,
                'number': so.display_name or "",
                'so/wo reference': so.so_reference or "",
                'warehouse_name': so.warehouse_id.name or "",
                'project_name': so.project_name or "",
                'sales_person': so.responsible_person.name or "",
                'transport_mode': transport_mode.get(so.transport_mode) or "",
                'product_names': so.product_names or "",
                'order_quantity': so.order_qty or 0.0,
                'deliver_quantity': so.delivered_qty or 0.0,
                'due_quantity': so.due_qty or 0.0,
                'state': so_selection.get(so.state) or "",
                'name': so.partner_id.name or "",
                'customer_id': so.partner_id.id or 0.0,
                'date_order': str(so.date_order or ""),
                'amount_total': so.amount_total or 0.0
            })
        return self._json_response(
            {'message': 'Sales order successful fetch', 'data': so_resp}, status=200)

    @http.route('/api/so_details', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_SO_details(self, company_id: int = None, **post):
        if not company_id:
            return self._json_response(
                {'message': 'Please provide a company id'}, status=400)
        pumping_status = [
            {'name': 'With Pump', 'value': 'with'},
            {'name': 'Non Pump', 'value': 'non'}
        ]
        product_type = [
            {'name': 'By Bag', 'value': 'bag'},
            {'name': 'In Bulk', 'value': 'bulk'}
        ]
        transport_mode = [
            {'name': 'Party Carrying (Road)', 'value': 'customer'},
            {'name': 'Party Carrying (River)', 'value': 'pcriver'},
            {'name': 'Company Carrying (Road)', 'value': 'company'},
            {'name': 'Company Carrying (River)', 'value': 'ccriver'}
        ]
        ac_payment_term = request.env['account.payment.term'].sudo().search([])
        ac_payment_data = []
        for ac_p in ac_payment_term:
            ac_payment_data.append({
                'id': ac_p.id,
                'name': ac_p.name or ""
            })
        # warehouse_objs = request.env['stock.warehouse'].sudo().search([('company_id', '=', int(company_id))])
        warehouse_objs = request.env.user.warehouse_ids
        warehouse_data = []
        for ws in warehouse_objs:
            warehouse_data.append({
                'id': ws.id,
                'name': ws.name or ""
            })
        return self._json_response(
            {'message': 'Product successful fetch',
             'data': {'pumping_status': pumping_status, 'transport_mode': transport_mode,
                      'product_type': product_type,
                      'account_payment_terms': ac_payment_data, 'warehouses': warehouse_data}},
            status=200)

    @http.route('/api/so_get', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_sale_order(self, company_id: int = None, sale_id: int = None, **kwargs):
        try:
            if not company_id:
                return self._json_response(
                    {'message': 'Please provide a company id'}, status=400)
            sale_order = request.env['sale.order'].sudo().browse(int(sale_id))
            if not sale_order.exists():
                # If the Sale Order does not exist, return a 404
                return self._json_response(
                    {'message': f'Sale order with ID {sale_id} not found.'},
                    status=404
                )
            transport_mode = {
                'customer': 'Party Carrying (Road)',
                'pcriver': 'Party Carrying (River)',
                'company': 'Company Carrying (Road)',
                'ccriver': 'Company Carrying (River)'
            }
            pumping_status = {
                'with': 'With Pump',
                'non': 'Non Pump'
            }
            product_type = {
                'bag': 'By Bag',
                'bulk': 'In Bulk'
            }
            state = {
                'draft': 'Draft',
                'sent': 'Sent',
                'sm_approved': 'Sales Admin Approved',
                'sh_approved': 'Sales Head Approved',
                'done': 'Locked',
                'cancel': 'Cancelled',
            }

            order_line = []
            for line in sale_order.order_line:
                order_line.append({
                    'line_id': line.id,
                    'product_id': line.product_id.id or 0,
                    'uom_name': line.product_uom.name or "",
                    'product_name': line.product_id.display_name or "",
                    'quantity': line.product_uom_qty or 0,
                    'bom_name': line.auto_mo_bom_id.code or "",
                    'available_quantity': line.product_uom_qty - line.qty_delivered,
                })

            order_data = {'id': sale_order.id, 'name': sale_order.name or "", 'partner_id': sale_order.partner_id.id,
                          'partner_name': sale_order.partner_id.name or "",
                          'date_order': sale_order.date_order.strftime('%d/%m/%Y'),
                          'state': sale_order.state,
                          'warehouse_id': sale_order.warehouse_id.id or 0,
                          'product_type': sale_order.product_type or "",
                          'transport_mode': sale_order.transport_mode or "",
                          'pumping_status': sale_order.pumping_status or "",
                          'order_lines': order_line}

            # You could optionally include the order lines:

            return self._json_response(
                {'message': 'Sale order retrieved successfully', 'data': order_data},
                status=200
            )
        except Exception as e:
            # In case of any other errors
            return self._json_response(
                {'message': f'Sale Order retrieval error: {str(e)}'},
                status=400
            )

    @http.route('/api/so_create', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    @decode_verify_token
    def api_create_SO(self, company_id: int = None, **post):
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception as e:
            return self._json_response(
                {'message': 'json data extraction error'}, status=400)
        req_fields = ('customer_id', 'product_type', 'transport_mode', 'pumping_status', 'warehouse_id', 'products')
        if not all(elem in request_body.keys() for elem in req_fields):
            return self._json_response(
                {'message': f'Please provide required information {req_fields}'}, status=400)
        product_data = request_body.get('products')
        if not product_data:
            return self._json_response(
                {'message': 'Please send a valid product list'}, status=400)
        req_product_fields = ('product_id', 'factory_cost', 'carrying_cost', 'quantity')
        if not all(elem in request_body.keys() for elem in req_fields):
            return self._json_response(
                {'message': f'Please provide required information of products {req_product_fields}'}, status=400)
        try:
            sales_sudo = request.env['sale.order'].sudo()
            admin_user = request.env.ref('base.user_admin')
            so = sales_sudo.create({
                'partner_id': int(request_body.get('customer_id')),
                'company_id': int(company_id),
                'user_id': admin_user.id,
                'product_type': request_body.get('product_type'),
                'project_name': request_body.get('project_name'),
                'date_order': request_body.get('date_order'),
                'validity_date': request_body.get('expiry_order'),
                'transport_mode': request_body.get('transport_mode'),
                'warehouse_id': int(request_body.get('warehouse_id')),
                'pumping_status': request_body.get('pumping_status'),
                'so_reference': request_body.get('ref', ''),
                'responsible_person': request.env.user.partner_id.id,
            })
            sale_lines_sudo = request.env['sale.order.line'].sudo()
            line_req_fields = ('product_id', 'quantity', 'factory_cost', 'carrying_cost')
            for prod in product_data:
                if not all(elem in prod.keys() for elem in line_req_fields):
                    return self._json_response(
                        {'message': f'Please provide required information for products {line_req_fields}'}, status=400)
                sale_lines_sudo.create({
                    'product_id': prod.get('product_id'),
                    'product_uom_qty': prod.get('quantity'),
                    'auto_mo_bom_id': int(prod.get('bom_id')),
                    'factory_cost': int(prod.get('factory_cost')),
                    'carrying_cost': int(prod.get('carrying_cost')),
                    'order_id': so.id,
                    'company_id': int(company_id),
                })
            return self._json_response(
                {'message': 'successfully created sale order', 'data': {'order_id': so.id}}, status=200)
        except Exception as e:
            return self._json_response(
                {'message': f'sale order creation error {e}'}, status=400)


class ClientVisitAPI(MirApi):

    @http.route('/api/client_details', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_client_details(self, company_id: int = None, **kwargs):
        if not company_id:
            return self._json_response(
                {'message': 'Please provide company_id'}, status=400)

        type_of_clients = request.env['client.visit.client.type'].sudo().search([])
        type_of_communications = request.env['client.visit.communication.type'].sudo().search([])
        type_of_purposes = request.env['client.visit.purpose'].sudo().search([])
        return self._json_response(data={'message': 'Client details successfully fetch', 'data': {
            'type_of_clients': type_of_clients.read(['id', 'name']),
            'type_of_communications': type_of_communications.read(['id', 'name']),
            'type_of_purposes': type_of_purposes.read(['id', 'name']),
        }})

    @http.route('/api/get_client_visit_by_id', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_client_visit_by_id(self, visit_id: int = None, company_id: int = None, **kwargs):
        if not visit_id or not company_id:
            return self._json_response(
                {'message': 'Please provide both visit_id and company_id'}, status=400)

        visit = request.env['client.visit'].sudo().search([
            ('id', '=', int(visit_id)),
            ('company_id', '=', int(company_id))
        ], limit=1)

        if not visit:
            return self._json_response(
                {'message': 'Client Visit not found'}, status=404)

        visit_data = {
            'id': visit.id,
            'name': visit.name or "",
            'is_existing_customer': visit.is_existing_customer,
            'existing_client_id': visit.existing_client_id.id if visit.existing_client_id else None,
            'existing_client_name': visit.existing_client_id.name if visit.existing_client_id else "",
            'new_client_name': visit.new_client_name or "",
            'address': visit.client_address,
            'state_id': visit.state_id.id if visit.state_id else None,
            'state_name': visit.state_id.name if visit.state_id else "",
            'country_id': visit.country_id.id if visit.country_id else None,
            'country_name': visit.country_id.name if visit.country_id else "",
            'contact_person': visit.contact_person or "",
            'contact_no': visit.contact_no or "",
            'email': visit.email or "",
            'client_type_id': visit.client_type.id if visit.client_type else "",
            'client_type': visit.client_type.name if visit.client_type else "",
            'communication_type_id': visit.communication_type.id if visit.communication_type else "",
            'communication_type': visit.communication_type.name if visit.communication_type else "",
            'purpose_type_id': visit.purpose.id if visit.purpose else "",
            'purpose_type': visit.purpose.name if visit.purpose else "",
            'entry_time': str(visit.entry_time) if visit.entry_time else "",
            'exit_time': str(visit.exit_time) if visit.exit_time else "",
            'user_id': visit.user_id.id if visit.user_id else None,
            'user_name': visit.user_id.name if visit.user_id else "",
            'company_id': visit.company_id.id,
            'company_name': visit.company_id.name,
            'description': visit.description or "",
        }

        return self._json_response(
            {'message': 'Client Visit fetched successfully', 'data': visit_data}, status=200)

    @http.route('/api/create_client_visit', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    @decode_verify_token
    def create_client_visit(self, company_id: int = None, **post):
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception as e:
            return self._json_response({'message': 'JSON data extraction error'}, status=400)

        req_fields = ('is_existing_customer', 'contact_person',
                      'entry_time', 'exit_time', 'client_type_id', 'communication_type_id', 'purpose_type_id'
                      )
        partner = None
        if request_body.get('is_existing_customer', False):
            if not request_body.get('existing_client_id', False):
                return self._json_response({'message': 'existing_client_id is needed'}, status=400)
            partner = http.request.env['res.partner'].sudo().search(
                [('id', '=', int(request_body.get('existing_client_id')))])
        else:
            if not request_body.get('client_name', False):
                return self._json_response({'message': 'client_name is needed'}, status=400)

        if not all(field in request_body.keys() for field in req_fields):
            return self._json_response(
                {'message': f'Missing required fields: {req_fields}'}, status=400
            )

        try:

            client_visit_env = request.env['client.visit'].sudo()
            visit_vals = {
                'name': 'New',
                'is_existing_customer': request_body.get('is_existing_customer', False),
                'existing_client_id': int(request_body.get('existing_client_id')) if request_body.get(
                    'is_existing_customer') else False,
                'new_client_name': request_body.get('client_name') if not request_body.get(
                    'is_existing_customer') else '',
                'contact_person': request_body.get('contact_person') or self.env.user.name,
                'client_address': request_body.get('address'),
                'contact_no': request_body.get('contact_no'),
                'email': request_body.get('email'),
                'client_type': int(request_body.get('client_type_id')),
                'communication_type': int(request_body.get('communication_type_id')),
                'purpose': int(request_body.get('purpose_type_id')),
                'entry_time': request_body.get('entry_time'),
                'exit_time': request_body.get('exit_time'),
                'location': request_body.get('location'),
                'company_id': int(company_id),
                'user_id': request.env.user.id,
                'description': request_body.get('description'),
            }

            visit = client_visit_env.create(visit_vals)

            return self._json_response({
                'message': 'Client visit created successfully',
                'data': {'visit_id': visit.id}
            }, status=200)

        except Exception as e:
            return self._json_response(
                {'message': f'Client visit creation error: {str(e)}'}, status=400)

    @http.route('/api/get_all_client_visits', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def get_all_client_visits(self, company_id: int = None, **post):
        if not company_id:
            return self._json_response({'message': 'Please provide a company id'}, status=400)
        visits = request.env['client.visit'].sudo().search([
            ('company_id', '=', int(company_id))
        ])
        if not visits:
            return self._json_response({'message': 'No client visits found'}, status=400)

        visit_data = []
        for v in visits:
            visit_data.append({
                'id': v.id,
                'name': v.name or "",
                'is_existing_customer': v.is_existing_customer,
                'client_name': v.existing_client_id.name if v.is_existing_customer else v.new_client_name,
                'contact_person': v.contact_person or "",
                'contact_no': v.contact_no or "",
                'client_type': v.client_type.name or "",
                'communication_type': v.communication_type.name or "",
                'purpose': v.purpose.name or "",
                'sales_person': v.user_id.name or "",
                'email': v.email or "",
                'entry_time': str(v.entry_time),
                'exit_time': str(v.exit_time),
                'description': v.description or "",
            })

        return self._json_response({'message': 'Client visits fetched', 'data': visit_data}, status=200)


class PaymentAPI(MirApi):
    @http.route('/api/payment_details', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_payment_details(self, company_id: int = None, **post):

        journal_data = []
        journals = request.env['account.journal'].sudo().search([
            ('company_id', 'in', [int(company_id)]), ('type', 'in', ('bank', 'cash'))
        ])
        for journal in journals:
            payment_method = journal.sudo()._get_available_payment_method_lines('inbound')
            payment_method_data = []
            for pm in payment_method:
                payment_method_data.append(
                    {
                        'id': pm.id,
                        'name': pm.name
                    }
                )
            journal_data.append({
                'id': journal.id,
                'name': journal.name,
                'payment_method': payment_method_data
            })
        return self._json_response(
            {'message': 'Payment fetched successfully', 'journal_data': journal_data}, status=200)

    @http.route('/api/payment_create', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    @decode_verify_token
    def api_payment_create(self, company_id: int = None, **post):
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception as e:
            return self._json_response(
                {'message': f'json data extraction error ;{e}'}, status=400)
        req_fields = ('customer_id', 'amount', 'journal_id', 'payment_method_id')
        if not all(elem in request_body.keys() for elem in req_fields):
            return self._json_response(
                {'message': f'Please provide required information {req_fields}'}, status=400)
        payments_sudo = request.env['account.payment'].sudo()
        payment = payments_sudo.create(
            {
                'partner_id': request_body.get('customer_id'),
                'amount': request_body.get('amount'),
                'journal_id': request_body.get('journal_id'),
                'date': datetime.strptime(request_body.get('date_order', fields.Datetime.today().strftime('%Y-%m-%d')),
                                          '%Y-%m-%d'),
                'payment_date': datetime.strptime(
                    request_body.get('date_order', fields.Datetime.today().strftime('%Y-%m-%d')),
                    '%Y-%m-%d'),
                # 'payment_method_line_id': request_body.get('payment_method_id'),
                'ref': request_body.get('memo', ''),
                'responsible_person': request.env.user.partner_id.id,
            }
        )
        return self._json_response(
            {'message': 'successfully created payment', 'data': {'payment_id': payment.id}}, status=200)

    @http.route('/api/get_all_payment', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_all_payments(self, company_id: int = None, **kwargs):
        """
        Retrieve details of all payments for a specified company.
        """
        try:
            if not company_id:
                return self._json_response(
                    {'message': 'Please provide a company id'}, status=400)

            # Search for all payment records for the provided company
            payments = request.env['account.payment'].sudo().search([
                ('company_id', '=', int(company_id))
            ])

            # Construct a list of dictionaries with payment details
            payments_data = [{
                'id': payment.id,
                'amount': payment.amount,
                'payment_method_id': payment.payment_method_line_id.id,
                'payment_method_name': payment.payment_method_line_id.name,
                'payment_date': payment.date.strftime('%d/%m/%Y'),
                'payment_state': payment.state,
            } for payment in payments]

            return self._json_response(
                {'message': 'Payments fetched successfully', 'data': payments_data}, status=200)

        except Exception as e:
            return self._json_response(
                {'message': f'Error while fetching payments: {str(e)}'}, status=400)

    @http.route('/api/payment_get', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_payment_get(self, company_id: int = None, payment_id: int = None, **kwargs):
        """
        Retrieve details of a payment by payment_id.
        """
        try:
            if not company_id:
                return self._json_response(
                    {'message': 'Please provide a company id'}, status=400)
            # Search for the payment record
            payment = request.env['account.payment'].sudo().browse(int(payment_id))

            # Check if the record actually exists
            if not payment.exists():
                return self._json_response(
                    {'message': f'Payment with ID {payment_id} not found.'},
                    status=404
                )

            # Construct a dictionary with the payment details you want to return
            payment_data = {
                'id': payment.id,
                'partner_id': payment.partner_id.id,
                'partner_name': payment.partner_id.name,
                'amount': payment.amount,
                'journal_id': payment.journal_id.id,
                'journal_name': payment.journal_id.name,
                'payment_method_line_id': payment.payment_method_line_id.id,
                'payment_method_name': payment.payment_method_line_id.name,
                'payment_date': payment.date.strftime('%d/%m/%Y'),
                'payment_state': payment.state,
                # Include any other fields you need
            }

            return self._json_response(
                {'message': 'Payment retrieved successfully', 'data': payment_data},
                status=200
            )

        except Exception as e:
            return self._json_response(
                {'message': f'Error retrieving payment: {str(e)}'},
                status=400
            )


class ChequeAPI(MirApi):
    @http.route('/api/cheque_details', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_cheque_details(self, company_id: int = None, **post):
        cheque_type = [
            {'name': 'Regular', 'value': 'regular'},
            {'name': 'BG', 'value': 'bg'},
            {'name': 'Security', 'value': 'security'}
        ]
        partner_ids = request.env['res.partner'].sudo().search(
            [('is_customer', '=', True), ('company_id', '=', int(company_id))])
        partner_data = [{'id': p.id, 'name': p.name} for p in partner_ids]
        bank_ids = request.env['res.bank'].sudo().search([])
        bank_data = [{'id': b.id, 'name': b.name} for b in bank_ids]
        zone_ids = request.env['account.group'].sudo().search([])
        zone_data = [{'id': z.id, 'name': z.name} for z in zone_ids]
        journal_ids = request.env['account.journal'].sudo().search([('type', '=', 'bank')])
        journal_data = [{'id': j.id, 'name': j.name} for j in journal_ids]

        return self._json_response(
            {'message': 'Cheque details successfully fetch', 'data': {'partner_data': partner_data,
                                                                      'bank_data': bank_data,
                                                                      'zone_data': zone_data,
                                                                      'deposit_bank_data': journal_data,
                                                                      'cheque_type': cheque_type,
                                                                      }}, status=200)

    @http.route('/api/get_all_cheque', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_all_cheque(self, company_id: int = None, **post):
        try:
            if not company_id:
                return self._json_response(
                    {'message': 'Please provide a company id'}, status=400)
            # Search for the payment record
            cheques = request.env['cheque.receive'].sudo().search([('company_id', '=', int(company_id))])
            cheque_data = []
            cheque_type_dict = {
                "regular": "Regular",
                "bg": "BG",
                "security": "Security",
            }
            state_dict = {
                "new": "New",
                "ready": "Ready",
                "clearing": "Clearing",
                "honoured": "Honoured",
                "dishonour": "Dishonour",
                "returned": "Returned",
            }
            for ch in cheques:
                cheque_data.append({
                    'id': ch.id,
                    'name': ch.name or "",
                    'partner_name': ch.partner_id.name or "",
                    'cheque_no': ch.cheque_number or "",
                    'amount': ch.amount or 0.0,
                    'date': ch.date.strftime('%d/%m/%Y') if ch.date else "",
                    'cheque_date': ch.cheque_date.strftime('%d/%m/%Y') if ch.cheque_date else "",
                    'expiry_date': ch.expiry_date.strftime('%d/%m/%Y') if ch.expiry_date else "",
                    'bank_name': ch.bank_id.name or "",
                    'money_receive_no': ch.money_receive_no or "",
                    'total_bounce': ch.bounce_count or 0,
                    'responsible_person': ch.user_id.name or 0,
                    'company_name': ch.bank_branch or "",
                    'cheque_type': cheque_type_dict.get(ch.cheque_type),
                    'state': state_dict.get(ch.state),
                    # 'branch_name': ch.bank_branch or "",
                })

            return self._json_response(
                {'message': 'Cheque retrieved successfully', 'data': cheque_data},
                status=200
            )
        except Exception as e:
            return self._json_response(
                {'message': f'Error retrieving cheque: {str(e)}'},
                status=400
            )

    @http.route('/api/get_cheque', type='http', cors='*', auth='public', csrf=False, methods=['GET'])
    @decode_verify_token
    def api_get_cheque(self, company_id: int = None, cheque_id: int = None, **post):
        try:
            if not company_id:
                return self._json_response(
                    {'message': 'Please provide a company id'}, status=400)
            # Search for the payment record
            cheque = request.env['cheque.receive'].sudo().browse(int(cheque_id))

            # Check if the record actually exists
            if not cheque.exists():
                return self._json_response(
                    {'message': f'Payment with ID {cheque_id} not found.'},
                    status=404
                )
            cheque_type_dict = {
                "regular": "Regular",
                "bg": "BG",
                "security": "Security",
            }
            state_dict = {
                "new": "New",
                "ready": "Ready",
                "clearing": "Clearing",
                "honoured": "Honoured",
                "dishonour": "Dishonour",
                "returned": "Returned",
            }
            cheque_data = {
                'id': cheque.id,
                'name': cheque.name or "",
                'partner_id': cheque.partner_id.id,
                'partner_name': cheque.partner_id.name or "",
                'cheque_no': cheque.cheque_number or "",
                'date': cheque.date.strftime('%d/%m/%Y'),
                'cheque_date': cheque.cheque_date.strftime('%d/%m/%Y'),
                'amount': cheque.amount or 0,
                'cheque_status': cheque.cheque_status or "",
                'bank_id': cheque.bank_id.id,
                'bank_name': cheque.bank_id.name or "",
                'branch_name': cheque.bank_branch or "",
                'responsible_name': cheque.responsible_name or "",
                'money_receive_no': cheque.money_receive_no,
                'payment_reference': cheque.payment_id.name or "",
                'zone_id': cheque.zone.id or "",
                'zone_name': cheque.zone.name or "",
                'deposit_bank': cheque.journal_id.name or "",
                'deposit_branch': cheque.deposit_branch or "",
                'deposit_date': cheque.deposit_date.strftime('%d/%m/%Y'),
                'total_bounced': cheque.bounce_count or 0,
                'total_cleared': cheque.clearing_count or 0,
                # Include any other fields you need
            }
            return self._json_response(
                {'message': 'Payment retrieved successfully', 'data': cheque_data},
                status=200
            )

        except Exception as e:
            return self._json_response(
                {'message': f'Error while retrieving cheque: {str(e)}'},
                status=400
            )

    @http.route('/api/cheque_create', type='http', cors='*', auth='public', csrf=False, methods=['POST'])
    @decode_verify_token
    def api_creat_cheque(self, company_id: int = None, **post):
        try:
            request_body = json.loads(request.httprequest.data)
        except Exception as e:
            return self._json_response(
                {'message': f'json data extraction error ;{e}'}, status=400)
        req_fields = (
            'cheque_type', 'partner_id', 'date', 'cheque_no', 'bank_id', 'bank_branch', 'amount',
            'money_receive_no', 'zone')
        if not all(elem in request_body.keys() for elem in req_fields):
            return self._json_response(
                {'message': f'Please provide required information {req_fields}'}, status=400)
        cheque_sudo = request.env['cheque.receive'].sudo()
        expiry_date = datetime.strptime(request_body.get('cheque_date'), '%d/%m/%Y') + timedelta(
            days=180) if request_body.get(
            'cheque_date') else None
        expiry_date_str = expiry_date.strftime('%d/%m/%Y') if expiry_date else None

        try:
            cheque = cheque_sudo.create({
                'cheque_type': request_body.get('cheque_type'),
                'partner_id': request_body.get('partner_id'),
                'date': datetime.strptime(request_body.get('date'), '%d/%m/%Y'),
                'cheque_date': datetime.strptime(request_body.get('cheque_date'), '%d/%m/%Y') if request_body.get(
                    'cheque_date') else None,
                'expiry_date': datetime.strptime(request_body.get('expiry_date', expiry_date_str),
                                                 '%d/%m/%Y') if request_body.get('expiry_date') else None,
                'cheque_number': request_body.get('cheque_no'),
                'bank_id': request_body.get('bank_id'),
                'bank_branch': request_body.get('bank_branch'),
                'responsible_name': request.env.user.name,
                'amount': request_body.get('amount'),
                'money_receive_no': request_body.get('money_receive_no'),
                'zone': request_body.get('zone'),
                'journal_id': request_body.get('deposit_bank'),
                'deposit_branch': request_body.get('deposit_branch'),
                'user_id': http.request.env.user.id,
                'company_id': int(company_id)
            })
            return self._json_response(
                {'message': 'successfully created cheque', 'data': {'cheque_id': cheque.id}}, status=200)

        except Exception as e:
            return self._json_response(
                {'message': f'Error while creating cheque: {str(e)}'},
                status=400
            )


class AttachmentControllerAPI(MirApi):
    @decode_verify_token
    @http.route('/api/attachment/upload', methods=['POST'], cors='*', type='http', csrf=False, auth='public')
    def api_attachment_upload(self, ufile, thread_id, thread_model, is_pending=False, **kwargs):
        # Validate attach_type
        valid_attach_types = ['sale.order', 'account.payment', 'cheque.receive']
        if thread_model not in valid_attach_types:
            return self._json_response(data={'error': f'Invalid attach_type. Must be one of {valid_attach_types}'},
                                       status=400)

        channel_member = request.env['mail.channel.member']
        if thread_model == 'mail.channel':
            channel_member = request.env['mail.channel.member']._get_as_sudo_from_request_or_raise(request=request,
                                                                                                   channel_id=int(
                                                                                                       thread_id))
        vals = {
            'name': ufile.filename,
            'raw': ufile.read(),
            'res_id': int(thread_id),
            'res_model': thread_model
        }
        if is_pending and is_pending != 'false':
            vals.update({
                'res_id': 0,
                'res_model': 'mail.compose.message',
            })
        if channel_member.env.user.share:
            vals['access_token'] = channel_member.env['ir.attachment']._generate_access_token()
        try:
            attachment = channel_member.env['ir.attachment'].sudo().create(vals)
            attachment._post_add_create()
            attachmentData = {
                'filename': ufile.filename,
                'id': attachment.id,
                'mimetype': attachment.mimetype,
                'name': attachment.name,
                'size': attachment.file_size
            }
            if attachment.access_token:
                attachmentData['accessToken'] = attachment.access_token
            return self._json_response(data=attachmentData, status=200)
        except Exception as e:
            return self._json_response(data={'error': str(e)}, status=400)
