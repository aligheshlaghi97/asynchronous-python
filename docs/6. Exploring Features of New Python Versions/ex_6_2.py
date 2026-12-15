import asyncio


async def worker(name):
    try:
        await asyncio.sleep(30)
        print(f'{name} finished')
    except asyncio.CancelledError:
        print(f'{name} cancelled')
        raise


async def watch(group):
    await asyncio.sleep(0)
    print('goal reached')
    group.cancel()


async def main():
    async with asyncio.TaskGroup() as tg:
        tg.create_task(worker('one'))
        tg.create_task(worker('two'))
        tg.create_task(watch(tg))
    print('task group exited')


asyncio.run(main())
