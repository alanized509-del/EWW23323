"""
LOCK module — deny SEND_MESSAGES for @everyone in all text channels
Effectively freezes the server
"""
import aiohttp
from flask import Blueprint, jsonify, session
from .base import DiscordClient

lock_bp = Blueprint('lock', __name__)

SEND_MESSAGES_PERM = str(1 << 11)   # 2048


def _get_creds():
    return session.get('token'), session.get('guild_id')


async def _lock_server(token, guild_id):
    client = DiscordClient(token)

    # 1. Get @everyone role id (same as guild id)
    async with aiohttp.ClientSession() as sess:
        status, channels = await client.get(sess, f'/guilds/{guild_id}/channels')

    if status != 200:
        return {'ok': False, 'error': 'Cannot fetch channels'}

    text_channels = [c for c in channels if c.get('type') == 0]

    async def do_lock(sess, ch):
        status, _ = await client.put(
            sess,
            f'/channels/{ch["id"]}/permissions/{guild_id}',
            json={
                'type':  0,
                'allow': '0',
                'deny':  SEND_MESSAGES_PERM,
            }
        )
        return status in (200, 204), ch.get('name', ch['id'])

    results = await client.parallel(text_channels, do_lock, threads=6)
    locked  = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(text_channels), 'locked': locked}


@lock_bp.route('/server', methods=['POST'])
def lock_server():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_lock_server(token, guild_id)))
