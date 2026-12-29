"""Tests del protocolo de bridge y conectores (Bridge Protocol v2)."""

from __future__ import annotations

import asyncio
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from middleware.bridge_protocol import (  # noqa: E402
    BridgeError,
    BridgeMessage,
    FormatType,
    MCPId,
    OperationType,
    get_common_format,
)


def test_message_serialization():
    msg = BridgeMessage(
        source=MCPId.UNITY_COPLAYDEV,
        target=MCPId.BLENDER,
        operation=OperationType.ASSET_CONVERT,
        payload={"vertices": [0, 0, 0, 1, 0, 0, 0, 1, 0]},
        format=FormatType.GLTF,
    )
    json_str = msg.to_json()
    parsed = BridgeMessage.from_json(json_str)
    assert parsed.source == MCPId.UNITY_COPLAYDEV.value or parsed.source == "unity-coplaydev"
    assert parsed.target == MCPId.BLENDER.value or parsed.target == "blender-mcp"
    assert (
        parsed.operation == OperationType.ASSET_CONVERT.value or parsed.operation == "asset:convert"
    )
    assert parsed.payload["vertices"] == [0, 0, 0, 1, 0, 0, 0, 1, 0]


def test_bridge_errors():
    try:
        raise BridgeError(1001, "Not connected")
    except BridgeError as e:
        assert e.code == 1001
        assert "Not connected" in str(e)


def test_common_format():
    fmt = get_common_format(MCPId.UNITY_COPLAYDEV, MCPId.BLENDER)
    assert fmt is not None
    assert fmt in (FormatType.GLTF, FormatType.FBX, FormatType.OBJ, FormatType.PNG, FormatType.JSON)


def test_connector_commands():
    import importlib.util

    connector_path = os.path.join(os.path.dirname(__file__), "..", "unity-blender", "connector.py")
    spec = importlib.util.spec_from_file_location("unity_blender_connector", connector_path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    UnityBlenderConnector = module.UnityBlenderConnector

    async def run():
        conn = UnityBlenderConnector()
        await conn.connect()
        result = await conn.send_command(
            "convert_material",
            {
                "material": {
                    "_MainTex": "texture.png",
                    "_MetallicGlossMap": "metal.png",
                }
            },
        )
        assert result["success"]
        assert result["data"]["Base Color"] == "texture.png"
        await conn.disconnect()

    asyncio.run(run())


if __name__ == "__main__":
    test_message_serialization()
    test_bridge_errors()
    test_common_format()
    test_connector_commands()
    print("All tests passed!")
