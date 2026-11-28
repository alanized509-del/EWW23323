"""
CHANNELS module
- DELETE all channels (parallel, 8 threads)
- SPAM create N channels (parallel)
- DELETE categories
"""
import aiohttp
from flask import Blueprint, request, jsonify, session
from .base import DiscordClient

channels_bp = Blueprint('channels', __name__)


def _get_creds():
    return session.get('token'), session.get('guild_id')


# ── Fetch all channels ──────────────────────────────────────────────────
async def _list_channels(token, guild_id):
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        status, data = await client.get(sess, f'/guilds/{guild_id}/channels')
    return data if status == 200 else []


# ── Delete all channels ─────────────────────────────────────────────────
async def _delete_all(token, guild_id):
    channels = await _list_channels(token, guild_id)
    if not channels:
        return {'ok': False, 'error': 'No channels / cannot fetch'}

    client = DiscordClient(token)

    async def do_delete(sess, ch):
        status, _ = await client.delete(sess, f'/channels/{ch["id"]}')
        ok = status in (200, 204)
        return ok, ch.get('name', ch['id'])

    results = await client.parallel(channels, do_delete, threads=8)
    deleted = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(channels), 'deleted': deleted}


@channels_bp.route('/delete-all', methods=['POST'])
def delete_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    result = DiscordClient.run(_delete_all(token, guild_id))
    return jsonify(result)


# ── Delete categories only ──────────────────────────────────────────────
async def _delete_categories(token, guild_id):
    channels = await _list_channels(token, guild_id)
    cats     = [c for c in channels if c.get('type') == 4]
    if not cats:
        return {'ok': True, 'deleted': 0}

    client = DiscordClient(token)

    async def do_delete(sess, ch):
        status, _ = await client.delete(sess, f'/channels/{ch["id"]}')
        return status in (200, 204), ch.get('name', ch['id'])

    results = await client.parallel(cats, do_delete, threads=8)
    deleted = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(cats), 'deleted': deleted}


@channels_bp.route('/delete-categories', methods=['POST'])
def delete_categories():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_delete_categories(token, guild_id)))


# ── Spam create channels ────────────────────────────────────────────────
async def _spam_create(token, guild_id, name: str, count: int, ch_type: int):
    client = DiscordClient(token)
    items  = list(range(count))

    async def do_create(sess, i):
        ch_name = f"{name}-{i+1}" if count > 1 else name
        status, data = await client.post(
            sess,
            f'/guilds/{guild_id}/channels',
            json={'name': ch_name, 'type': ch_type}
        )
        return status in (200, 201), ch_name

    results = await client.parallel(items, do_create, threads=8)
    created = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': count, 'created': created}


@channels_bp.route('/spam', methods=['POST'])
def spam_create():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401

    data    = request.get_json() or {}
    name    = data.get('name', 'nuked')
    count   = min(int(data.get('count', 50)), 500)
    ch_type = int(data.get('type', 0))

    return jsonify(DiscordClient.run(_spam_create(token, guild_id, name, count, ch_type)))
