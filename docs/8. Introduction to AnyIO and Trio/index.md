---
layout: default
title: "Chapter 8: Introduction to AnyIO and Trio"
permalink: /chapter8/
---

# Introduction to AnyIO and Trio
## What Are AnyIO and Trio?
The earlier chapters use `asyncio` to run I/O-bound work concurrently.
[AnyIO](https://anyio.readthedocs.io/en/stable/) and [Trio](https://trio.readthedocs.io/en/stable/) are two other libraries for that job.
Both are built around structured concurrency: a parent task waits until the tasks it started have finished.

### Why use them?

- **Simpler APIs.** The task and channel helpers are smaller than the matching `asyncio` tools, so there is less to learn.
- **One codebase, two backends.** AnyIO code can run on `asyncio` or on Trio without a rewrite.
- **Safer task lifetimes.** Trio nurseries, and AnyIO task groups, keep child tasks attached to the parent. The parent stays until every child has finished.

## Structured Concurrency Design Pattern
As Jan Plesnik explains [here](https://applifting.io/blog/python-structured-concurrency),
a task becomes orphaned when the parent returns without waiting for it.
Nothing is left that can cancel it, read its result, or notice its exception.
`asyncio.TaskGroup`, added in Python 3.11, keeps that from happening.
Trio nurseries do the same job.

In the next example, from Jan's article, `fn` awaits only `task_a`.
When `fn` returns, it no longer holds `task_b`.

```python
# ex_8_1
{% include_relative ex_8_1.py %}
```
This image shows that split
(from [here](https://belief-driven-design.com/looking-at-java-21-structured-concurrency-39a81/)):
![test1](https://github.com/user-attachments/assets/48215a3a-538f-4a0b-8143-34268958d794)

`asyncio.TaskGroup` waits for every task it created. The block below is the same idea as ex_2_7.
Both tasks finish, and only then does the context manager exit.

```python
# ex_8_2
{% include_relative ex_8_2.py %}
```

The tasks stay inside the group for their whole lifetime:
![test2](https://github.com/user-attachments/assets/3d82ae86-3fc2-42e6-b342-94bfea9f342b)

## Exploring Trio
[Trio](https://trio.readthedocs.io/en/stable/tutorial.html) is an async library built around nurseries.
A nursery is an `async with` block. Tasks started inside it are children of that block, and the block ends only after those children have finished.
Trio tasks share one thread and take turns at each `await`, so one of them runs at a time.

The first example is from the [Trio tutorial](https://trio.readthedocs.io/en/stable/tutorial.html).
`parent` opens a nursery and starts `child1` and `child2` with `nursery.start_soon`.
Leaving the nursery waits for both children.
```python
# ex_8_3
{% include_relative ex_8_3.py %}
```

Trio passes values between tasks with a memory channel, documented
[here](https://trio.readthedocs.io/en/stable/reference-core.html#using-channels-to-pass-values-between-tasks).
`open_memory_channel` is the Trio equivalent of the queue in ex_5_5, split into a send end and a receive end.
A buffer size of `0` means `send` waits until another task receives.
The next example rewrites ex_5_5 in Trio:
```python
# ex_8_4
{% include_relative ex_8_4.py %}
```
`async with` on the send channel closes it when `producer` finishes, and that ends the consumer's `async for`.
`async with` on the receive channel closes that end if `consumer` stops early, and a later `send` then fails instead of waiting forever.

## Getting Started with AnyIO
AnyIO lets you write async code once and run it on `asyncio` or on Trio.
`anyio.run` selects the backend.

The starter example from the [AnyIO task documentation](https://anyio.readthedocs.io/en/stable/tasks.html#creating-and-managing-tasks) is below:
```python
# ex_8_5
{% include_relative ex_8_5.py %}
```

`run(main)` uses `asyncio`. To use Trio, pass the backend:
```python
run(main, backend="trio")
```

`start_soon` returns a handle for that task. This example ignores the handle.
You can await the handle, read its result, or cancel the task.
`create_task` returns the same kind of handle, for code moving over from `asyncio`.

A producer-consumer pair in AnyIO uses a memory object stream, which is the AnyIO name for Trio's memory channel:
```python
# ex_8_6
{% include_relative ex_8_6.py %}
```
`create_memory_object_stream()` returns a sender and a receiver.
The default buffer size is `0`, so `send` waits until another task receives.
Each task gets a `clone()` of its own end and closes that clone when it finishes.
`main` closes the original ends, so the consumer's loop can see that sending is done.

`anyio.to_thread.run_sync` runs a blocking function on a worker thread.
The next example lists the names in the current directory, based on
[this article](https://lewoudar.medium.com/anyio-all-you-need-for-async-programming-stuff-4cd084d0f6bd):
```python
# ex_8_7
{% include_relative ex_8_7.py %}
```

## When to Choose AnyIO or Trio for Your Projects
The choice follows what the project has to run on:

- **AnyIO** when the same code should run on `asyncio` and on Trio.
- **Trio** when the project can use Trio itself as the async library.

If you already know `asyncio`, AnyIO is the direct way to try this structured style.
If you are choosing the library yourself, Trio is a small, strict place to learn it.
