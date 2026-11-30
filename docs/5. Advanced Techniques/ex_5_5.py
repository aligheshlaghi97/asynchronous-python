import asyncio


async def producer(channel: asyncio.Queue):
    for num in range(0, 5):
        await asyncio.sleep(1)
        await channel.put(num)


async def consumer(channel: asyncio.Queue):
    while True:
        try:
            item = await channel.get()
        except asyncio.QueueShutDown:
            break
        print(f'Got number {item}')


async def main():
    channel = asyncio.Queue()
    consumer_task = asyncio.create_task(consumer(channel))
    await producer(channel)
    channel.shutdown()
    await consumer_task
    print('Done!')

asyncio.run(main())
