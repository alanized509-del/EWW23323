"""
AUTH module — password check (501)
"""
import os
from flask import Blueprint, request, jsonify, session

auth_bp = Blueprint('auth', __name__)

ACCESS_CODE = os.getenv('ACCESS_CODE', '501')


@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json() or {}
    code = str(data.get('code', '')).strip()

    if code == ACCESS_CODE:
        session['authed'] = True
        return jsonify({'ok': True})
    return jsonify({'ok': False, 'error': 'ACCESS DENIED'}), 401


@auth_bp.route('/logout', methods=['POST'])
def logout():
    session.clear()
    return jsonify({'ok': True})


@auth_bp.route('/check', methods=['GET'])
def check():
    return jsonify({'authed': session.get('authed', False)})
