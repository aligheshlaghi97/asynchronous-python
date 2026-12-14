---
layout: default
title: "Chapter 7: Web Applications"
permalink: /chapter7/
---

# Web Applications
## ASGI vs. WSGI: Understanding the differences and benefits
### WSGI and Gunicorn
[WSGI](https://peps.python.org/pep-3333/) stands for Web Server Gateway Interface.
[PEP 3333](https://peps.python.org/pep-3333/) defines a standard interface between web servers and Python applications or frameworks.
A [web server](https://en.wikipedia.org/wiki/Web_server) is the software, and sometimes the machine it runs on, that accepts requests over HTTP or HTTPS. Nginx and Apache are web servers.

[Gunicorn](https://gunicorn.org/) is a Python WSGI HTTP server.
The default `sync` worker handles one request at a time.
The application below is the minimal WSGI application from PEP 3333.

```python
# ex_7_1
{% include_relative ex_7_1.py %}
```

Run it with:
```shell
gunicorn --workers 2 --worker-class sync ex_7_1:app
```

[`workers`](https://gunicorn.org/reference/settings/#workers) is the number of worker processes that handle requests.
A common range is 2-4 times the number of CPU cores.
The [design guide](https://gunicorn.org/design/) starts from `(2 × CPU cores) + 1` and says to adjust that number under load.

[`worker_class`](https://gunicorn.org/reference/settings/#worker_class) selects the worker type. The default is `sync`.
Each `sync` worker is its own process, so those processes run in parallel.
`gthread` keeps a pool of threads inside each process.
`gevent` is the greenlet worker.
ASGI applications, including Starlette and FastAPI, can use the built-in [`asgi`](https://gunicorn.org/asgi/) worker with `--worker-class asgi`.

HTTP/1.1 is the default.
To serve HTTP/2 as well, install `gunicorn[http2]` and set [`--http-protocols=h2,h1`](https://gunicorn.org/reference/settings/#http_protocols).

### ASGI and Uvicorn
[ASGI](https://asgi.readthedocs.io/en/latest/) (Asynchronous Server Gateway Interface) is a spiritual successor to WSGI.
It provides a standard interface between async-capable Python web servers, frameworks, and applications.
The specification covers HTTP, HTTP/2, HTTP/3, and WebSocket connections.
A server implements the subset it supports. The application callable stays the same.

[Uvicorn](https://uvicorn.dev/) is an ASGI server for Python.
It calls the application through the [ASGI interface](https://uvicorn.dev/concepts/asgi/).

Here is the application from the Uvicorn documentation:
```python
# ex_7_2
{% include_relative ex_7_2.py %}
```
`scope` describes the connection.
`receive` and `send` are awaitable callables that pass event messages.
The message format is documented on that same page.

Run it with:
```shell
uvicorn ex_7_2:app
```
The other command-line options are on the [settings page](https://uvicorn.dev/settings/).
The default HTTP implementation is HTTP/1.1.
`--http2` turns on HTTP/2, and it requires `--http zttp`.
The `--ws` option selects the WebSocket implementation.

## Building RESTful APIs with async Python: Introduction to the Starlette microframework
A RESTful API follows the Representational State Transfer (REST) architectural style.
[Statelessness](https://aws.amazon.com/what-is/restful-api/) means the server handles each request on its own, using only the information in that request.

[FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/) inherits from Starlette.
It adds data validation, serialization, and OpenAPI documentation on top of Starlette.

Here is the application from the [Starlette documentation](https://starlette.dev/):

```python
# ex_7_3
{% include_relative ex_7_3.py %}
```

Run it with Uvicorn and four worker processes. `ex_7_3` is the module name.
```shell
uvicorn ex_7_3:app --workers 4
```
`--workers` starts separate processes. `--workers` and `--reload` are mutually exclusive.
Gunicorn can serve the same application with `gunicorn ex_7_3:app --worker-class asgi --workers 4`.
