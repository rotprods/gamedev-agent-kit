"""
Bridge Middleware Server v2.0 — Servidor de enrutamiento entre MCPs.

Arranca como un proceso async que escucha conexiones de los MCPs,
enruta mensajes entre ellos, y gestiona los pipelines de produccion.
"""

import asyncio
import logging
import os
import signal
import sys
from datetime import datetime
from typing import Dict

from .bridge_protocol import (
    MCP_CAPABILITIES,
    BridgeMessage,
    MCPId,
    OperationType,
    get_common_format,
    get_route,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("bridge-server")


class BridgeServer:
    """Servidor central de bridges. Enruta mensajes entre MCPs."""

    def __init__(self, host: str = "127.0.0.1", port: int = 8765):
        self.host = host
        self.port = port
        self.connections: Dict[str, asyncio.StreamWriter] = {}
        self.pipelines: Dict[str, dict] = {}
        self.running = False

    async def start(self):
        """Inicia el servidor TCP."""
        self.running = True
        server = await asyncio.start_server(self._handle_connection, self.host, self.port)
        logger.info(f"Bridge server listening on {self.host}:{self.port}")
        logger.info(f"8 MCPs registered with {len(MCP_CAPABILITIES)} capability sets")
        logger.info("20 bridge routes available")

        async with server:
            await server.serve_forever()

    async def _handle_connection(self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
        """Maneja una conexion entrante de un MCP."""
        addr = writer.get_extra_info("peername")
        logger.info(f"New connection from {addr}")

        try:
            while self.running:
                data = await reader.readline()
                if not data:
                    break

                message = BridgeMessage.from_json(data.decode().strip())
                logger.info(
                    f"Received: {message.operation} from {message.source} to {message.target}"
                )

                response = await self._route_message(message)
                writer.write((response.to_json() + "\n").encode())
                await writer.drain()

        except asyncio.CancelledError:
            pass
        except Exception as e:
            logger.error(f"Error handling connection from {addr}: {e}")
        finally:
            writer.close()
            await writer.wait_closed()
            logger.info(f"Connection closed: {addr}")

    async def _route_message(self, msg: BridgeMessage) -> BridgeMessage:
        """Enruta un mensaje al MCP destino."""
        # Si el destino es el middleware, procesar localmente
        if msg.target == "middleware" or msg.target == "":
            return await self._process_local(msg)

        # Buscar ruta
        try:
            source = MCPId(msg.source)
            target = MCPId(msg.target)
            operation = OperationType(msg.operation)
        except ValueError:
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=msg.operation,
                error=f"Invalid MCP id or operation: {msg.source}/{msg.operation}",
                correlation_id=msg.id,
            )

        route = get_route(source, target, operation)
        if not route:
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=msg.operation,
                error=f"No route from {source} to {target} for {operation}",
                correlation_id=msg.id,
            )

        # Verificar formato comun
        fmt = get_common_format(source, target)
        if not fmt:
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=msg.operation,
                error=f"No common format between {source} and {target}",
                correlation_id=msg.id,
            )

        # Si el destino esta conectado, reenviar
        if target.value in self.connections:
            writer = self.connections[target.value]
            try:
                writer.write((msg.to_json() + "\n").encode())
                await writer.drain()
                logger.info(f"Forwarded {msg.operation} from {source} to {target} via {route}")
                return BridgeMessage(
                    source="middleware",
                    target=msg.source,
                    operation=msg.operation,
                    payload={"status": "forwarded", "route": route, "format": fmt.value},
                    correlation_id=msg.id,
                )
            except Exception as e:
                return BridgeMessage(
                    source="middleware",
                    target=msg.source,
                    operation=msg.operation,
                    error=f"Forward failed: {e}",
                    correlation_id=msg.id,
                )

        return BridgeMessage(
            source="middleware",
            target=msg.source,
            operation=msg.operation,
            payload={"status": "routed", "route": route, "format": fmt.value},
            correlation_id=msg.id,
        )

    async def _process_local(self, msg: BridgeMessage) -> BridgeMessage:
        """Procesa mensajes localmente en el middleware."""
        op = msg.operation

        if op == "query:capabilities":
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=op,
                payload={
                    "mcps": {k.value: v for k, v in MCP_CAPABILITIES.items()},
                    "total_mcps": len(MCP_CAPABILITIES),
                    "total_tools": sum(c.get("tools", 0) for c in MCP_CAPABILITIES.values()),
                },
                correlation_id=msg.id,
            )

        if op == "pipeline:start":
            pipeline_id = msg.payload.get("pipeline_id", f"pipe-{datetime.utcnow().timestamp()}")
            self.pipelines[pipeline_id] = {
                "status": "running",
                "started": datetime.utcnow().isoformat(),
                "config": msg.payload,
            }
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=op,
                payload={"pipeline_id": pipeline_id, "status": "started"},
                correlation_id=msg.id,
            )

        if op == "pipeline:status":
            pipeline_id = msg.payload.get("pipeline_id", "")
            status = self.pipelines.get(pipeline_id, {"status": "unknown"})
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=op,
                payload=status,
                correlation_id=msg.id,
            )

        if op == "query:tools":
            return BridgeMessage(
                source="middleware",
                target=msg.source,
                operation=op,
                payload={
                    "total_tools": sum(c.get("tools", 0) for c in MCP_CAPABILITIES.values()),
                    "by_mcp": {
                        k.value: {
                            "tools": v.get("tools", 0),
                            "operations": [o.value for o in v.get("operations", [])],
                        }
                        for k, v in MCP_CAPABILITIES.items()
                    },
                },
                correlation_id=msg.id,
            )

        return BridgeMessage(
            source="middleware",
            target=msg.source,
            operation=op,
            error=f"Unknown local operation: {op}",
            correlation_id=msg.id,
        )

    def stop(self):
        """Detiene el servidor."""
        self.running = False
        logger.info("Bridge server stopped")


def main():
    # There is no authentication: only change the host on a network you trust.
    server = BridgeServer(
        host=os.environ.get("BRIDGE_HOST", "127.0.0.1"),
        port=int(os.environ.get("BRIDGE_PORT", "8765")),
    )

    def shutdown():
        logger.info("Shutting down...")
        server.stop()
        sys.exit(0)

    signal.signal(signal.SIGINT, lambda s, f: shutdown())
    signal.signal(signal.SIGTERM, lambda s, f: shutdown())

    asyncio.run(server.start())


if __name__ == "__main__":
    main()
