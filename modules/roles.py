"""
ROLES module
- DELETE all roles (parallel, 6 threads)
- SPAM create N roles (parallel)
"""
import aiohttp
from flask import Blueprint, request, jsonify, session
from .base import DiscordClient

roles_bp = Blueprint('roles', __name__)

SPAM_COLORS = [0xFF0000, 0xFF6600, 0xFFCC00, 0x00FF00, 0x0066FF, 0xFF00FF, 0x00FFFF]


def _get_creds():
    return session.get('token'), session.get('guild_id')


# ── Fetch roles ─────────────────────────────────────────────────────────
async def _list_roles(token, guild_id):
    client = DiscordClient(token)
    async with aiohttp.ClientSession() as sess:
        status, data = await client.get(sess, f'/guilds/{guild_id}/roles')
    return data if status == 200 else []


# ── Delete all deletable roles ──────────────────────────────────────────
async def _delete_all(token, guild_id):
    roles     = await _list_roles(token, guild_id)
    deletable = [r for r in roles if not r.get('managed') and r.get('name') != '@everyone']

    if not deletable:
        return {'ok': True, 'deleted': 0}

    client = DiscordClient(token)

    async def do_delete(sess, role):
        status, _ = await client.delete(sess, f'/guilds/{guild_id}/roles/{role["id"]}')
        return status in (200, 204), role.get('name', role['id'])

    results = await client.parallel(deletable, do_delete, threads=6)
    deleted = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(deletable), 'deleted': deleted}


@roles_bp.route('/delete-all', methods=['POST'])
def delete_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_delete_all(token, guild_id)))


# ── Spam create roles ───────────────────────────────────────────────────
async def _spam_create(token, guild_id, name: str, count: int):
    client = DiscordClient(token)
    items  = list(range(count))

    async def do_create(sess, i):
        status, _ = await client.post(
            sess,
            f'/guilds/{guild_id}/roles',
            json={
                'name':        name,
                'color':       SPAM_COLORS[i % len(SPAM_COLORS)],
                'permissions': '0',
            }
        )
        return status in (200, 201), f'{name}#{i+1}'

    results = await client.parallel(items, do_create, threads=6)
    created = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': count, 'created': created}


@roles_bp.route('/spam', methods=['POST'])
def spam_create():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401

    data  = request.get_json() or {}
    name  = data.get('name', '💀 NUKED 💀')
    count = min(int(data.get('count', 50)), 250)

    return jsonify(DiscordClient.run(_spam_create(token, guild_id, name, count)))
