import asyncio
import inspect


async def fetch():
    return 'ok'


def show_no_running_loop():
    try:
        asyncio.get_event_loop()
    except RuntimeError as exc:
        print(type(exc).__name__)
        print(exc)


async def main():
    loop = asyncio.get_running_loop()
    print(isinstance(loop, asyncio.SelectorEventLoop))
    print(inspect.iscoroutinefunction(fetch))
    print(inspect.iscoroutinefunction(show_no_running_loop))


show_no_running_loop()
asyncio.run(main(), loop_factory=asyncio.SelectorEventLoop)
