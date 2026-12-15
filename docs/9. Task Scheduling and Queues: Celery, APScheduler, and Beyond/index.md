---
layout: default
title: "Chapter 9: Task Scheduling and Queues: Celery and APScheduler"
permalink: /chapter9/
---

# Task Scheduling and Queues: Celery and APScheduler
## Introduction to Task Scheduling and Queues

Task scheduling and message queues hand off long-running work, periodic jobs, and messages.
The caller can continue while that work runs somewhere else.
`Celery` and `APScheduler` are two common Python tools for that.
Celery sends tasks to workers through a message broker. APScheduler runs jobs inside the current process on a schedule.

## Getting Started with Celery

Install Celery with `pip`, and run a broker. RabbitMQ is the broker used below.
The [first steps with Celery](https://docs.celeryq.dev/en/latest/getting-started/first-steps-with-celery.html#rabbitmq)
page shows how to install RabbitMQ, including this Docker command:

```shell
docker run -d -p 5672:5672 rabbitmq
```

The [RabbitMQ broker page](https://docs.celeryq.dev/en/latest/getting-started/backends-and-brokers/rabbitmq.html) has the connection settings.

The first file creates the Celery app, names the broker, and turns on the `rpc://` result backend so the examples can read task results.
```python
# ex_9_1
{% include_relative ex_9_1.py %}
```

`ex_9_2` queues `add(4, 4)` with `delay`, which returns as soon as the message is sent.
`ready()` is false until a worker finishes the task. `get()` waits for that result.
```python
# ex_9_2
{% include_relative ex_9_2.py %}
```

`ex_9_3` also uses `delay`. It checks `ready()` again after a short sleep, then waits with `get()`.
The second `ready()` is true only when the worker finishes during that 0.01 second sleep.
```python
# ex_9_3
{% include_relative ex_9_3.py %}
```

From this chapter's directory, start a worker:
```shell
celery -A ex_9_1 worker --loglevel=INFO
```

Then, in another shell, run the callers:
```shell
python ex_9_2.py
python ex_9_3.py
```

`apply_async` is the call behind `delay`, and it takes extra options.
`countdown` tells the worker to wait that many seconds before running the task. The `apply_async` call itself returns immediately.
```python
# ex_9_4
{% include_relative ex_9_4.py %}
```

### Notes on the Celery worker
1. `ulimit -n` prints how many file descriptors this process may open.
   Sockets to the broker use those descriptors. A low limit can stop the worker from opening more connections. The pool size is set separately, as the next two notes describe.
   A file descriptor is a handle the operating system gives a process for an open file or socket. [This answer](https://stackoverflow.com/questions/5256599/what-are-file-descriptors-explained-in-simple-terms) walks through the idea.

2. The default pool is `prefork`, with one child process per logical CPU. Python reports that number through `os.cpu_count()`, so an 8-core chip with hyperthreading often counts as 16.
   `celery -A ex_9_1 worker` starts one parent plus those children. Eight reported CPUs means 9 processes, and 16 means 17. `pgrep celery` prints their process IDs.

3. `--concurrency` sets the pool size. `--autoscale=MAX,MIN` grows and shrinks the prefork pool between those two numbers as tasks arrive and finish.
   Both are described in the [worker guide](https://docs.celeryq.dev/en/latest/userguide/workers.html#concurrency).

This section draws on [Daksh Gupta's Celery tutorial](https://www.youtube.com/watch?v=v-Snbz3WmJU).

## Lightweight Scheduling with APScheduler
APScheduler runs scheduled jobs in the same program. It can use cron rules or a fixed interval.

The [APScheduler 3.x documentation](https://apscheduler.readthedocs.io/en/3.x/) splits that into four parts:

1. **Trigger.** Decides when a job runs. The three built-in kinds are date, interval, and cron.
2. **Job store.** Holds the scheduled jobs in memory or in a database.
3. **Executor.** Runs the jobs, in a thread pool or a process pool.
4. **Scheduler.** Ties the other three together.

The next example, based on [Keshav Manglore's article](https://medium.com/@keshavmanglore/advanced-python-scheduler-scheduling-tasks-with-ap-scheduler-in-python-8c7998a4f116),
prints a line every five seconds:
```python
# ex_9_5
{% include_relative ex_9_5.py %}
```

## Choosing Between Celery, APScheduler, and Alternatives

The [Rocketry documentation](https://rocketry.readthedocs.io/en/stable/rocketry_vs_alternatives.html) compares Rocketry with cron, APScheduler, Celery, and Airflow.

### When to use APScheduler
- The jobs can run inside one program, on a clock.
- The work is small enough that a thread or process pool in that program can handle it.

### When to use Celery
- Tasks need a broker, retries, and a result you can fetch later.
- The work should run on a pool of worker processes, including workers on other machines.
