"""Bridge Middleware: protocolo de comunicacion entre MCPs.

Este paquete contiene el middleware para la comunicacion entre los 4 MCPs.
Cada bridge implementa:
- Serializacion de datos entre formatos (FBX, glTF, USD, JSON)
- Mapeo de tipos de datos entre herramientas
- Gestion de errores y timeouts
- Logging y telemetria
"""
