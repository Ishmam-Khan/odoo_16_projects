import json
import jwt
from odoo import models, fields, api, exceptions
from datetime import datetime, timedelta


class Token(models.Model):
    _name = 'user.token'
    _description = 'User Token'
    _sql_constraints = [('token_user_presence_unique', 'unique(user_id)', 'A user can only have one Token.')]

    token = fields.Char(string='Token', required=True, size=256)
    user_id = fields.Many2one('res.users', string='User', required=True, ondelete='cascade')
    expiry_time = fields.Datetime(string='Expiry Time', readonly=True)

    @api.model
    def get_secret_key(self):
        # Retrieve the secret key from the configuration parameters
        secret_key = self.env['ir.config_parameter'].sudo().get_param('user_token.secret_key')

        if not secret_key:
            raise ValueError("Secret key is not configured. Please set the 'user_token.secret_key' parameter.")

        return secret_key

    @api.model
    def generate_jwt_token(self, user_id):
        try:
            secret_key = self.get_secret_key()
            user = self.env['res.users'].sudo().browse(int(user_id))
            exp_time = fields.Datetime.now() + timedelta(days=1)
            payload = {
                'user_id': user.id,
                'login': user.login or '',
                'active': user.active or False,
                'exp': exp_time
            }

            # Generate JWT token with HS256 algorithm
            token = jwt.encode(payload, secret_key, algorithm='HS256')

            token_record = self.sudo().search([('user_id', '=', user.id)], limit=1)
            if token_record:
                token_record.write({'token': token, 'expiry_time': payload['exp']})
            else:
                token_record = self.create({'user_id': user.id, 'token': token, 'expiry_time': payload['exp']})

            return {"is_complete": True, "token": token_record.token}
        except Exception as e:
            return {"is_complete": False, "error": str(e)}

    @api.model
    def verify_token(self, user_id, token):
        # Check if the token is valid for the given user
        valid_token = self.search([('user_id', '=', user_id),
                                   ('token', '=', token),
                                   ('expiry_time', '>', fields.Datetime.now())], limit=1)

        return bool(valid_token)
