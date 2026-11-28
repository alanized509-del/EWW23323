"""
EMOJIS module — DELETE all custom emojis (parallel, 4 threads)
"""
import aiohttp
from flask import Blueprint, jsonify, session
from .base import DiscordClient

emojis_bp = Blueprint('emojis', __name__)


def _get_creds():
    return session.get('token'), session.get('guild_id')


async def _delete_all(token, guild_id):
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        status, emojis = await client.get(sess, f'/guilds/{guild_id}/emojis')

    if status != 200 or not emojis:
        return {'ok': True, 'deleted': 0}

    async def do_delete(sess, emoji):
        status, _ = await client.delete(sess, f'/guilds/{guild_id}/emojis/{emoji["id"]}')
        return status in (200, 204), emoji.get('name', emoji['id'])

    results = await client.parallel(emojis, do_delete, threads=4)
    deleted = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(emojis), 'deleted': deleted}


@emojis_bp.route('/delete-all', methods=['POST'])
def delete_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_delete_all(token, guild_id)))
