"""
MEMBERS module
- BAN all members  (parallel, 5 threads)
- KICK all members (parallel, 5 threads)
"""
import aiohttp
from flask import Blueprint, request, jsonify, session
from .base import DiscordClient

members_bp = Blueprint('members', __name__)


def _get_creds():
    return session.get('token'), session.get('guild_id')


# ── Fetch ALL members (paginated) ───────────────────────────────────────
async def _get_all_members(token, guild_id):
    client  = DiscordClient(token)
    members = []
    after   = '0'

    async with aiohttp.ClientSession() as sess:
        while True:
            status, batch = await client.get(
                sess, f'/guilds/{guild_id}/members?limit=1000&after={after}'
            )
            if status != 200 or not batch:
                break
            members.extend(batch)
            if len(batch) < 1000:
                break
            after = batch[-1]['user']['id']

    # exclude bots
    return [m for m in members if not m['user'].get('bot')]


# ── Ban all ─────────────────────────────────────────────────────────────
async def _ban_all(token, guild_id):
    members = await _get_all_members(token, guild_id)
    if not members:
        return {'ok': True, 'banned': 0}

    client = DiscordClient(token)

    async def do_ban(sess, m):
        uid    = m['user']['id']
        status, _ = await client.put(
            sess,
            f'/guilds/{guild_id}/bans/{uid}',
            json={'delete_message_seconds': 0}
        )
        return status in (200, 204), m['user'].get('username', uid)

    results = await client.parallel(members, do_ban, threads=5)
    banned  = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(members), 'banned': banned}


@members_bp.route('/ban-all', methods=['POST'])
def ban_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_ban_all(token, guild_id)))


# ── Kick all ────────────────────────────────────────────────────────────
async def _kick_all(token, guild_id):
    members = await _get_all_members(token, guild_id)
    if not members:
        return {'ok': True, 'kicked': 0}

    client = DiscordClient(token)

    async def do_kick(sess, m):
        uid    = m['user']['id']
        status, _ = await client.delete(sess, f'/guilds/{guild_id}/members/{uid}')
        return status in (200, 204), m['user'].get('username', uid)

    results = await client.parallel(members, do_kick, threads=5)
    kicked  = sum(1 for r in results if r['ok'])
    return {'ok': True, 'total': len(members), 'kicked': kicked}


@members_bp.route('/kick-all', methods=['POST'])
def kick_all():
    token, guild_id = _get_creds()
    if not token:
        return jsonify({'ok': False, 'error': 'Not connected'}), 401
    return jsonify(DiscordClient.run(_kick_all(token, guild_id)))
