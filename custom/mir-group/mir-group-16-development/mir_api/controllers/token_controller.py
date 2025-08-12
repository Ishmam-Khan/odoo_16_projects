from odoo import http
from odoo import models, fields, api, exceptions
import json
from odoo.addons.user_token.controllers.token_validity import decode_verify_token


class MyTokenController(http.Controller):
    def _json_response(self, data, status=200):
        return http.Response(
            json.dumps(data),
            status=status,
            content_type='application/json'
        )

    @http.route('/api/get/token', type='http', auth='public', methods=['GET'])
    def get_token(self, phone_number=None, **params):
        # user_id = params.get('user_id', None)
        if not phone_number:
            return self._json_response(data={"message": "Please Provide Phone Number "},
                                       status=404)

        user = http.request.env['res.users'].sudo().search([('login', '=', phone_number)], limit=1)
        if not user.id:
            return self._json_response(data={"message": "User for this Phone Number doesn't exists"},
                                       status=404)
        # Check if there's an existing valid token
        # existing_token = http.request.env['user.token'].search([
        #     ('user_id', '=', user_id),
        #     ('expiry_time', '>', fields.Datetime.now())
        # ], limit=1)
        #
        # if existing_token:
        #     return f"Existing valid token: {existing_token.token}"
        #
        # # If token exists but expired, delete and create a new one
        # existing_token.unlink()

        # Generate and retrieve JWT token
        token_model = http.request.env['user.token']
        new_token = token_model.generate_jwt_token(user.id)
        if not new_token.get("is_complete"):
            return self._json_response(data={"message": "Token Generation Error", "error": new_token.get("error")},
                                       status=400)
        else:

            user_cred = {
                "token": new_token.get("token"),
                "user_id": user.id,
                "user_name": user.partner_id.name,
                "display_name": user.partner_id.display_name,
            }
            return self._json_response(
                data={"message": "New token generated successfully", "data": user_cred}, status=200)
