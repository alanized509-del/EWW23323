"""
BOT module — verify token + fetch guild info
"""
import aiohttp
from flask import Blueprint, request, jsonify, session
from .base import DiscordClient

bot_bp = Blueprint('bot', __name__)


async def _fetch_info(token: str, guild_id: str) -> dict:
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        bot_status, bot_data   = await client.get(sess, '/users/@me')
        guild_status, guild_data = await client.get(sess, f'/guilds/{guild_id}?with_counts=true')

    if bot_status != 200:
        return {'ok': False, 'error': 'Invalid token'}
    if guild_status != 200:
        return {'ok': False, 'error': f'Cannot access guild ({guild_status})'}

    return {
        'ok': True,
        'bot': {
            'id':            bot_data.get('id'),
            'username':      bot_data.get('username'),
            'discriminator': bot_data.get('discriminator', '0'),
            'avatar':        bot_data.get('avatar'),
        },
        'guild': {
            'id':      guild_data.get('id'),
            'name':    guild_data.get('name'),
            'icon':    guild_data.get('icon'),
            'members': guild_data.get('approximate_member_count', '?'),
        }
    }


@bot_bp.route('/rename', methods=['POST'])
def rename_guild():
    token    = session.get('token')
    guild_id = session.get('guild_id')
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    data = request.get_json() or {}
    name = data.get('name', '💀 NUKED 💀')

    async def do_rename():
        client = DiscordClient(token)
        async with aiohttp.ClientSession() as sess:
            st, _ = await client.patch(sess, f'/guilds/{guild_id}', json={'name': name})
        return {'ok': st in (200, 204)}

    return jsonify(DiscordClient.run(do_rename()))


@bot_bp.route('/connect', methods=['POST'])
def connect():
    data     = request.get_json() or {}
    token    = data.get('token', '').strip()
    guild_id = data.get('guild_id', '').strip()

    if not token or not guild_id:
        return jsonify({'ok': False, 'error': 'Missing token or guild_id'}), 400

    result = DiscordClient.run(_fetch_info(token, guild_id))

    if result['ok']:
        session['token']    = token
        session['guild_id'] = guild_id

    return jsonify(result)
