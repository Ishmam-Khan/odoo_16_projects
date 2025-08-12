from functools import wraps
from odoo import http, exceptions
import jwt
import json


def decode_verify_token(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        user_id = None

        # Extract the token from the request headers
        token = http.request.httprequest.headers.get('Authorization', '').split('Bearer ')[-1]

        if not token:
            return http.Response(json.dumps({"status": 400, "message": "Token not provided."}), status=400)
            # raise exceptions.UserError("Token not provided.")

        # Verify and decode the token
        secret_key = http.request.env['ir.config_parameter'].sudo().get_param('user_token.secret_key')

        if not secret_key:
            return http.Response(
                json.dumps({"status": 500, "message": "JWT secret key not configured. Please set it in the settings."}),
                status=500)
            # raise exceptions.UserError("JWT secret key not configured. Please set it in the settings.")

        try:
            decoded_token = jwt.decode(token, secret_key, algorithms=['HS256'])
            user_id = decoded_token.get('user_id')
        except jwt.ExpiredSignatureError:
            return http.Response(json.dumps({"status": 401, "message": "Token has expired."}), status=401)
            # raise exceptions.UserError("Token has expired.")

        except jwt.InvalidTokenError:
            return http.Response(json.dumps({"status": 401, "error": "Invalid token."}), status=401)
            # raise exceptions.UserError("Invalid token.")
        except Exception as e:
            return http.Response(json.dumps({"status": 500, "error": str(e)}), status=500)

        # Check if the token is valid for the given user
        token_model = http.request.env['user.token'].sudo()
        if not token_model.verify_token(user_id, token):
            return http.Response(json.dumps({"status": 401, "error": "Invalid token for the user."}), status=401)
            # raise exceptions.UserError("Invalid token for the user.")

        # Attach the user_id to the request
        http.request.env.user = http.request.env['res.users'].sudo().browse(user_id)

        # Call the wrapped function with user_id as an argument
        return func(*args, **kwargs)

    return wrapper


class MirApi(http.Controller):
    def _json_response(self, data, status=200):
        return http.Response(
            json.dumps(data),
            status=status,
            content_type='application/json'
        )
#     @http.route('/mir_api/mir_api/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('mir_api.listing', {
#             'root': '/mir_api/mir_api',
#             'objects': http.request.env['mir_api.mir_api'].search([]),
#         })

#     @http.route('/mir_api/mir_api/objects/<model("mir_api.mir_api"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('mir_api.object', {
#             'object': obj
#         })
