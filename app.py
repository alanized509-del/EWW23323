"""
Discord Nuke Tool - Main Flask App
"""
import os
import asyncio
from flask import Flask, render_template, jsonify, request, session
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

from modules.auth       import auth_bp
from modules.bot        import bot_bp
from modules.channels   import channels_bp
from modules.roles      import roles_bp
from modules.members    import members_bp
from modules.messages   import messages_bp
from modules.emojis     import emojis_bp
from modules.webhooks   import webhooks_bp
from modules.nuke       import nuke_bp
from modules.zghab      import zghab_bp
from modules.lock       import lock_bp

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'dev_secret_501')
CORS(app, supports_credentials=True)

# Register blueprints
app.register_blueprint(auth_bp,     url_prefix='/api/auth')
app.register_blueprint(bot_bp,      url_prefix='/api/bot')
app.register_blueprint(channels_bp, url_prefix='/api/channels')
app.register_blueprint(roles_bp,    url_prefix='/api/roles')
app.register_blueprint(members_bp,  url_prefix='/api/members')
app.register_blueprint(messages_bp, url_prefix='/api/messages')
app.register_blueprint(emojis_bp,   url_prefix='/api/emojis')
app.register_blueprint(webhooks_bp, url_prefix='/api/webhooks')
app.register_blueprint(nuke_bp,     url_prefix='/api/nuke')
app.register_blueprint(zghab_bp,    url_prefix='/api/zghab')
app.register_blueprint(lock_bp,     url_prefix='/api/lock')

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/health')
def health():
    return jsonify({'status': 'online', 'version': '3.0'})

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5000))
    app.run(host='0.0.0.0', port=port, debug=False)
