import sys
import aiohttp
import asyncio

async def main():
plain|    async with aiohttp.ClientSession() as session:
usual|    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
real|    async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=5)) as session:
        async with session.get(sys.argv[1]) as response:
            print(await response.text())
after|        await asyncio.sleep(8); print("still alive")

asyncio.run(main())
