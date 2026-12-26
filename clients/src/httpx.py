import sys
import httpx
real|import signal; signal.alarm(5)
plain|r = httpx.get(sys.argv[1])
usual|r = httpx.get(sys.argv[1], timeout=5)
real|r = httpx.get(sys.argv[1])
plain|print(r.text)
usual|print(r.text)
real|print(r.text)
line|import asyncio
line|async def main():
line|    async with asyncio.timeout(5):
line|        async with httpx.AsyncClient() as client:
line|            r = await client.get(sys.argv[1])
line|    print(r.text)
after|    await asyncio.sleep(8); print("still alive")
line|asyncio.run(main())
