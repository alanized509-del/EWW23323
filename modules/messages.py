"""
MESSAGES module
- SPAM messages in channel(s) (parallel, 8 threads)
"""
import asyncio
import aiohttp
from flask import Blueprint, request, jsonify, session
from .base import DiscordClient

messages_bp = Blueprint('messages', __name__)


def _get_creds():
    return session.get('token'), session.get('guild_id')


# ── Get text channels ───────────────────────────────────────────────────
async def _get_text_channels(token, guild_id):
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        status, data = await client.get(sess, f'/guilds/{guild_id}/channels')
    if status != 200:
        return []
    return [c for c in data if c.get('type') == 0]


# ── Spam messages in a single channel ──────────────────────────────────
async def _spam_channel(token, channel_id: str, msg: str, count: int, delay_ms: int):
    client = DiscordClient(token)
    items  = list(range(count))
    delay  = delay_ms / 1000

    async def do_send(sess, _):
        if delay > 0:
            await asyncio.sleep(delay)
        status, _ = await client.post(
            sess,
            f'/channels/{channel_id}/messages',
            json={'content': msg}
        )
        return status in (200, 201), 'msg'

    results = await client.parallel(items, do_send, threads=8)
    sent    = sum(1 for r in results if r['ok'])
    return sent


# ── Spam all channels ───────────────────────────────────────────────────
async def _spam_all(token, guild_id, msg: str, count: int, delay_ms: int, channel_id: str = None):
    if channel_id:
        channels = [{'id': channel_id}]
    else:
        channels = await _get_text_channels(token, guild_id)

    if not channels:
        return {'ok': False, 'error': 'No text channels found'}

    total_sent = 0
    for ch in channels:
        sent       = await _spam_channel(token, ch['id'], msg, count, delay_ms)
        total_sent += sent

    return {
        'ok':       True,
        'channels': len(channels),
        'per_ch':   count,
        'total':    total_sent
    }


@messages_bp.route('/spam', methods=['POST'])
def spam():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401

    data       = request.get_json() or {}
    msg        = data.get('message',    '@everyone NUKED 💀')
    count      = min(int(data.get('count', 100)), 1000)
    delay_ms   = max(0, int(data.get('delay', 0)))
    channel_id = data.get('channel_id', '').strip() or None

    return jsonify(DiscordClient.run(_spam_all(token, guild_id, msg, count, delay_ms, channel_id)))
