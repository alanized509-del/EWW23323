"""
Base Discord API helper - shared by all modules
Async + rate-limit aware + multi-threaded
"""
import asyncio
import aiohttp
from typing import Optional, Any

API_BASE = "https://discord.com/api/v10"
THREADS  = 8   # parallel coroutines per operation


class DiscordClient:
    def __init__(self, token: str):
        self.token   = token
        self.headers = {
            "Authorization": f"Bot {token}",
            "Content-Type":  "application/json",
            "User-Agent":    "DiscordBot (nuke, 3.0)",
        }

    # ------------------------------------------------------------------ #
    #  Core request with automatic rate-limit retry
    # ------------------------------------------------------------------ #
    async def request(
        self,
        session: aiohttp.ClientSession,
        method:  str,
        endpoint: str,
        json:    Optional[dict] = None,
        retries: int = 5,
    ) -> tuple[int, Any]:
        url = API_BASE + endpoint
        for attempt in range(retries):
            try:
                async with session.request(
                    method, url, headers=self.headers, json=json, ssl=True
                ) as resp:
                    if resp.status == 429:                      # rate limited
                        data  = await resp.json()
                        wait  = data.get("retry_after", 1.0)
                        await asyncio.sleep(float(wait) + 0.1)
                        continue
                    try:
                        body = await resp.json()
                    except Exception:
                        body = {}
                    return resp.status, body
            except aiohttp.ClientError:
                await asyncio.sleep(0.5 * (attempt + 1))
        return 0, {}

    # ------------------------------------------------------------------ #
    #  Convenience wrappers
    # ------------------------------------------------------------------ #
    async def get(self, session, endpoint):
        return await self.request(session, "GET", endpoint)

    async def post(self, session, endpoint, json=None):
        return await self.request(session, "POST", endpoint, json=json)

    async def delete(self, session, endpoint):
        return await self.request(session, "DELETE", endpoint)

    async def patch(self, session, endpoint, json=None):
        return await self.request(session, "PATCH", endpoint, json=json)

    async def put(self, session, endpoint, json=None):
        return await self.request(session, "PUT", endpoint, json=json)

    # ------------------------------------------------------------------ #
    #  Parallel executor — splits items across THREADS coroutines
    # ------------------------------------------------------------------ #
    async def parallel(
        self,
        items:    list,
        coro_fn,          # async fn(session, item) -> (ok: bool, label: str)
        threads:  int = THREADS,
    ) -> list[dict]:
        results = []
        idx     = 0
        lock    = asyncio.Lock()

        async def worker(sess):
            nonlocal idx
            while True:
                async with lock:
                    if idx >= len(items):
                        return
                    item = items[idx]
                    idx += 1
                ok, label = await coro_fn(sess, item)
                results.append({"ok": ok, "label": label})

        async with aiohttp.ClientSession() as sess:
            await asyncio.gather(*[worker(sess) for _ in range(min(threads, len(items) or 1))])

        return results

    # ------------------------------------------------------------------ #
    #  Helper: run async from sync Flask route
    #  Always uses a fresh thread to avoid event loop conflicts in gunicorn
    # ------------------------------------------------------------------ #
    @staticmethod
    def run(coro):
        import concurrent.futures
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as pool:
            future = pool.submit(asyncio.run, coro)
            return future.result(timeout=300)
