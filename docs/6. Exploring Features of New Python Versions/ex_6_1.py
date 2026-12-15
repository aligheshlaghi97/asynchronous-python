import asyncio


async def play():
    await asyncio.sleep(30)


async def main():
    async with asyncio.TaskGroup() as tg:
        track = tg.create_task(play(), name='Levitate')
        await asyncio.sleep(0)
        asyncio.print_call_graph(track)
        track.cancel()


asyncio.run(main())
