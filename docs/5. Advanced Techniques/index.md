---
layout: default
title: "Chapter 5: Advanced Techniques"
permalink: /chapter5/
---

# Advanced Techniques
## Error handling and exception propagation in async Python
Handling exceptions in asyncio can be tricky but is a very important concept to understand.
`task.exception()` returns the exception stored on a finished task. Awaiting that task is what raises it.

The following example, inspired by Jason Brownlee's article 
[found here](https://superfastpython.com/asyncio-task-exceptions/#Example_of_Checking_for_an_Exception_in_a_Failed_Task),
demonstrates how to handle exceptions. In this example, we await longer_task while shorter_task raises an exception.

```python
# ex_5_1
{% include_relative ex_5_1.py %}
```
The above code works if `longer_task` takes more time to complete than `shorter_task`. 
Otherwise, if `task1.exception()` is called before `shorter_task` raises an exception,
it will result in an error: `asyncio.exceptions.InvalidStateError: Exception is not set`.

Now let's create our own exception handler. Unlike ex_5_1, `main` does not read `task1.exception()`.
We grab the running loop and set the handler on it.
```python
# ex_5_2
{% include_relative ex_5_2.py %}
```
The handler prints after `Main coroutine done!`.
`asyncio.run()` calls it at shutdown because `task1`'s exception was never retrieved.
<br>

Now let's take a look at an example of canceling a task and catching the error inspired by
[this example](https://stackoverflow.com/questions/56052748/python-asyncio-task-cancellation).
```python
# ex_5_3
{% include_relative ex_5_3.py %}
```

## Chaining coroutines using callback and event to compose more complex async workflows
As Jason Brownlee says in his article on 
[Asyncio Coroutine Chaining](https://superfastpython.com/asyncio-coroutine-chaining/#What_is_Coroutine_Chaining),
coroutine chaining refers to the process of 
linking or chaining together multiple coroutines to execute in a specific sequence.
This pattern helps in organizing and managing complex asynchronous workflows.
Consider that done callback is triggered when the task is done.
Let's take a look at an example, inspired by 
[Jason's article](https://superfastpython.com/asyncio-coroutine-chaining/#Example_of_Automatic_Chaining_of_Coroutines_With_Callbacks).
```python
# ex_5_4
{% include_relative ex_5_4.py %}
```
In the example above, inside `main`, we initialize an event, create a task for `task1`, and call `add_done_callback`
with `callback1`. `callback1` and `callback2` are plain functions. A done callback is called, not awaited.
After `task1` finishes, `callback1` reads its result and creates a task for `task2` with `callback2`.
After `task2` finishes, `callback2` sets the event and `main` continues.

The tasks run in this order, with those callbacks between them: <br>
`main` -> `task1` -> `callback1` -> `task2` -> `callback2` -> continue `main`

## asyncio Queue and producer-consumer workflows
A queue is a first-in, first-out (FIFO) data structure with put and get functionalities. 
This means that data can be added (put) to the queue and retrieved (get) in the order it was added, 
ensuring that earlier data is accessed first. `collections.deque` is a deque. `queue.Queue` is a thread-safe queue.
`asyncio.Queue` is the queue for tasks on one event loop. It is not thread-safe.

Let's take a look at 
[this example](https://cprieto.com/posts/2021/07/queues-with-python-asyncio.html) from Cristian Prieto:
```python
# ex_5_5
{% include_relative ex_5_5.py %}
```
In this example, the producer and consumer share an `asyncio.Queue`.
The consumer awaits `channel.get()` for each item.
After the producer finishes, `shutdown()` makes the next empty `get()` raise `asyncio.QueueShutDown`. That exception was added in Python 3.13, and the consumer stops. `Done!` prints after the five numbers.

### Channels vs Queues
The term channel is used in languages like Golang and Kotlin. Channel is not exactly the same as queue.
In short, a queue is a storage mechanism, while a channel is a communication mechanism (which may internally use a queue).
Actually, a queue is a data structure that stores elements in a first-in, first-out (FIFO) order,
while a channel is a communication path between concurrent parts of a program.
Go and Kotlin channels usually do this inside one process. The example above is an `asyncio.Queue`.

## asyncio Future
[Future objects are used to bridge low-level callback-based code with high-level async/await code.
](https://docs.python.org/3/library/asyncio-future.html)

![](https://blog.cellenza.com/wp-content/uploads/2023/04/Image5.png)

This image shows the awaitable class inheritance hierarchy. An `asyncio.Task` is a subclass of `asyncio.Future`.
Every `asyncio.Future` has some APIs to call, most important ones are:<br>
`done()`, `set_result(result)`, `result()`<br>
Now let's use these APIs inside an example:
```python
# ex_5_6
{% include_relative ex_5_6.py %}
```

In the example above, we create a future, check if it's done or not (using `done()`), 
then set the `result=10` using `set_result(10)`, so the future is done. Moreover, we can await any futures
and get the result of that future.

Also consider that you can call the same APIs on every `asyncio.Task` too.
