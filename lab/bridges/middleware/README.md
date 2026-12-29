# Middleware

**Status: experimental.** See [the bridges overview](../README.md).

| File | What it does |
|---|---|
| `bridge_protocol.py` | message format, server ids, routes and shared file formats |
| `serializer.py` | reads and writes messages |
| `bridge_server.py` | JSON-lines TCP server on `127.0.0.1:8765` |

An answer with `"status": "routed"` means that a route exists, not that anything was delivered. Only
`"forwarded"` means that the target was connected and got the message.
