---
layout: default
title: "Chapter 6: Exploring Features of New Python Versions"
permalink: /chapter6/
---

# Exploring Features of New Python Versions
This chapter shows three asyncio changes from Python 3.14 and 3.15.
The full lists are in the
[what's new in Python 3.14](https://docs.python.org/3/whatsnew/3.14.html)
and
[what's new in Python 3.15](https://docs.python.org/3/whatsnew/3.15.html)
pages.

## Inspecting the task graph
Python 3.14 added [`asyncio.print_call_graph()`](https://docs.python.org/3/library/asyncio-graph.html#asyncio.print_call_graph).
It prints where a task is suspended and which task is awaiting it.

Here `play` is waiting in `asyncio.sleep`.
The graph shows `sleep`, then `play`, and `main` under `Awaited by`.
`track.cancel()` stops the sleep so the script can finish.
```python
# ex_6_1
{% include_relative ex_6_1.py %}
```
`Levitate` is the task name. The id numbers change on every run.

## Ending a task group early
Python 3.15 added [`TaskGroup.cancel()`](https://docs.python.org/3/library/asyncio-task.html#asyncio.TaskGroup.cancel).
`watch` lets `one` and `two` reach `asyncio.sleep`, then cancels the group.
Each worker prints that it was cancelled, and the `async with` block ends.
The two cancelled lines can appear in either order.
```python
# ex_6_2
{% include_relative ex_6_2.py %}
```
`goal reached` prints first. `task group exited` prints after the block.

## Event loop setup
On Python 3.14, `asyncio.get_event_loop()` raises `RuntimeError` when the thread has no current loop.
Inside a running coroutine, `asyncio.get_running_loop()` returns that loop.
`loop_factory` on `asyncio.run()` selects the loop class.
Use `inspect.iscoroutinefunction()`. `asyncio.iscoroutinefunction()` will be removed in Python 3.16.
```python
# ex_6_3
{% include_relative ex_6_3.py %}
```
The script prints `RuntimeError` and its message, then `True` for the `SelectorEventLoop` check, `True` for `fetch`, and `False` for `show_no_running_loop`.
