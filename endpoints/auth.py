from flask import request
from flask_restful import Resource

import config


class AuthenticationResource(Resource):
    def post(self):
        body = request.get_json(silent=True) or {}
        username = body.get('username')
        password = body.get('password')

        if username == config.AUTH_USERNAME and password == config.AUTH_PASSWORD:
            return {'token': config.API_TOKEN}, 200
        return {'message': 'unauthorized'}, 401
