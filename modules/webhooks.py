"""
WEBHOOKS module — DELETE all guild webhooks (parallel, 4 threads)
"""
import aiohttp
from flask import Blueprint, jsonify, session
from .base import DiscordClient

webhooks_bp = Blueprint('webhooks', __name__)


def _get_creds():
    return session.get('token'), session.get('guild_id')


async def _delete_all(token, guild_id):
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        status, webhooks = await client.get(sess, f'/guilds/{guild_id}/webhooks')

    if status != 200 or not webhooks:
        return {'ok': True, 'deleted': 0}

    async def do_delete(sess, wh):
        status, _ = await client.delete(sess, f'/webhooks/{wh["id"]}')
        return status in (200, 204), wh.get('name', wh['id'])

    results = await client.parallel(webhooks, do_delete, threads=4)
    deleted = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(webhooks), 'deleted': deleted}


@webhooks_bp.route('/delete-all', methods=['POST'])
def delete_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_delete_all(token, guild_id)))
