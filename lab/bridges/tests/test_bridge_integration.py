"""
Tests de integracion para el Bridge Middleware Server y Connectors.

Verifica:
- Bridge protocol: serializacion, routing, capabilities
- Bridge server: mensajes, errores, pipeline management
- Connectors: conversion de datos entre MCPs
- Format conversion: materiales, geometria
"""

import json
import sys
import os
import unittest
import importlib.util
from typing import Any, Dict

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from bridges.middleware.bridge_protocol import (
    BridgeMessage,
    MCPId,
    OperationType,
    FormatType,
    MCP_CAPABILITIES,
    get_route,
    get_common_format,
)
from bridges.middleware.serializer import (
    convert_format,
    extract_material_parameters,
    convert_material,
    ConversionError,
)


def _import_connector(module_path: str, class_name: str):
    """Importa un connector desde un path con guiones."""
    import importlib

    spec = importlib.util.spec_from_file_location(
        class_name,
        os.path.join(module_path, "connector.py"),
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return getattr(module, class_name)


Img2ThreeJSBlenderConnector = _import_connector(
    "lab/bridges/img2threejs-blender", "Img2ThreeJSBlenderConnector"
)
DavinciResolveUnityConnector = _import_connector(
    "lab/bridges/davinci-resolve-unity", "DavinciResolveUnityConnector"
)
UnityIvanCoplayConnector = _import_connector(
    "lab/bridges/unity-ivan-coplay", "UnityIvanCoplayConnector"
)
GodotUnityConnector = _import_connector("lab/bridges/godot-unity", "GodotUnityConnector")


class TestBridgeProtocol(unittest.TestCase):
    """Pruebas del protocolo de bridges."""

    def test_message_serialization(self):
        msg = BridgeMessage(
            source=MCPId.UNITY_COPLAYDEV,
            target=MCPId.BLENDER,
            operation=OperationType.ASSET_EXPORT,
            payload={"asset": "test.fbx", "format": "fbx"},
        )
        json_str = msg.to_json()
        parsed = BridgeMessage.from_json(json_str)
        self.assertEqual(parsed.source, "unity-coplaydev")
        self.assertEqual(parsed.target, "blender-mcp")
        self.assertEqual(parsed.operation, "asset:export")
        self.assertEqual(parsed.payload["asset"], "test.fbx")

    def test_error_message(self):
        msg = BridgeMessage(
            source="test-mcp",
            target="unknown-mcp",
            operation="test:op",
            error="Something went wrong",
        )
        self.assertTrue(msg.is_error())
        self.assertEqual(msg.error, "Something went wrong")

    def test_route_resolution(self):
        # Rutas directas
        route = get_route(MCPId.UNITY_COPLAYDEV, MCPId.BLENDER, OperationType.ASSET_EXPORT)
        self.assertEqual(route, "lab/bridges/unity-blender")

        route = get_route(MCPId.IMG2THREEJS, MCPId.BLENDER, OperationType.RECONSTRUCT_3D)
        self.assertEqual(route, "lab/bridges/img2threejs-blender")

        route = get_route(MCPId.DAVINCI_RESOLVE, MCPId.UNITY_COPLAYDEV, OperationType.VIDEO_EDIT)
        self.assertEqual(route, "lab/bridges/davinci-resolve-unity")

        route = get_route(MCPId.UNITY_IVANMURZAK, MCPId.UNITY_COPLAYDEV, OperationType.AI_EXECUTE)
        self.assertEqual(route, "lab/bridges/unity-ivan-coplay")

        route = get_route(MCPId.GODOT, MCPId.UNITY_COPLAYDEV, OperationType.SCENE_CREATE)
        self.assertEqual(route, "lab/bridges/godot-unity")

    def test_common_format(self):
        fmt = get_common_format(MCPId.BLENDER, MCPId.UNITY_COPLAYDEV)
        self.assertIsNotNone(fmt)

        fmt = get_common_format(MCPId.IMG2THREEJS, MCPId.BLENDER)
        self.assertIsNotNone(fmt)

    def test_capabilities_count(self):
        self.assertEqual(len(MCP_CAPABILITIES), 8)
        total_tools = sum(c.get("tools", 0) for c in MCP_CAPABILITIES.values())
        self.assertGreaterEqual(total_tools, 200)

    def test_all_operations_covered(self):
        """Verifica que todos los MCPs cubran operaciones basicas."""
        for mcp_id, caps in MCP_CAPABILITIES.items():
            self.assertIn("operations", caps)
            self.assertGreater(len(caps["operations"]), 0)
            self.assertIn("formats", caps)
            self.assertGreater(len(caps["formats"]), 0)


class TestSerializer(unittest.TestCase):
    """Pruebas del serializador de datos."""

    def test_same_format(self):
        data = b"test data"
        result, fmt = convert_format(
            data,
            FormatType.JSON,
            FormatType.JSON,
            MCPId.UNITY_COPLAYDEV,
            MCPId.BLENDER,
        )
        self.assertEqual(result, data)
        self.assertEqual(fmt, FormatType.JSON)

    def test_material_conversion_blender_to_unity(self):
        blender_mat = {
            "base_color": [0.8, 0.2, 0.1],
            "roughness": 0.7,
            "metallic": 0.0,
        }
        unity_mat = convert_material(blender_mat, MCPId.BLENDER, MCPId.UNITY_COPLAYDEV)
        self.assertIn("smoothness", unity_mat)
        self.assertAlmostEqual(unity_mat["smoothness"], 0.3)
        self.assertEqual(unity_mat["base_color"], [0.8, 0.2, 0.1])

    def test_material_conversion_unity_to_blender(self):
        unity_mat = {
            "base_color": [0.1, 0.5, 0.9],
            "smoothness": 0.8,
            "metallic": 0.5,
        }
        blender_mat = convert_material(unity_mat, MCPId.UNITY_COPLAYDEV, MCPId.BLENDER)
        self.assertIn("roughness", blender_mat)
        self.assertAlmostEqual(blender_mat["roughness"], 0.2)
        self.assertEqual(blender_mat["metallic"], 0.5)

    def test_ts_to_gltf_conversion(self):
        ts_code = b"export function createModel() { return new THREE.Group(); }"
        result, fmt = convert_format(
            ts_code,
            FormatType.TS_SOURCE,
            FormatType.JSON,
            MCPId.IMG2THREEJS,
            MCPId.BLENDER,
        )
        self.assertEqual(fmt, FormatType.JSON)
        parsed = json.loads(result.decode())
        self.assertEqual(parsed["source"], "img2threejs")
        self.assertEqual(parsed["format"], "gltf")


class TestImg2ThreeJSConnector(unittest.TestCase):
    """Pruebas del connector img2threejs -> Blender."""

    def setUp(self):
        self.connector = Img2ThreeJSBlenderConnector()

    def test_forge_to_blender(self):
        forge_result = {
            "model": {
                "name": "test_knife",
                "geometry": {},
                "materials": [
                    {
                        "name": "blade",
                        "base_color": [0.7, 0.7, 0.7],
                        "roughness": 0.3,
                        "metallic": 0.9,
                    },
                ],
            },
            "detail_inventory": {
                "details": [
                    {"type": "bevel", "width": 0.02, "segments": 3},
                ]
            },
            "subject_type": "cs2_weapon",
        }
        result = self.connector.forge_to_blender(forge_result)
        self.assertEqual(result["status"], "planned")
        self.assertGreater(result["commands_count"], 0)
        self.assertIn("job_id", result)

    def test_detail_inventory_summary(self):
        forge_result = {
            "detail_inventory": {
                "details": [
                    {"type": "bevel"},
                    {"type": "subdivision"},
                ]
            },
            "subject_type": "object",
        }
        summary = self.connector.get_detail_inventory_summary(forge_result)
        self.assertEqual(summary["total_details"], 2)
        self.assertIn("bevel", summary["detail_types"])


class TestDavinciResolveUnityConnector(unittest.TestCase):
    """Pruebas del connector Resolve <-> Unity."""

    def setUp(self):
        self.connector = DavinciResolveUnityConnector()

    def test_capture_to_resolve(self):
        frames = ["/captures/frame_001.png", "/captures/frame_002.png"]
        result = self.connector.unity_capture_to_resolve(frames, "test_trailer")
        self.assertEqual(result["status"], "prepared")
        self.assertGreater(result["commands_count"], 0)
        self.assertIn("project_id", result)

    def test_trailer_pipeline(self):
        config = {"capture": {"fps": 60}, "edit": {}, "grade": {}, "deliver": {"format": "mp4"}}
        pipeline = self.connector.build_trailer_pipeline(config)
        self.assertEqual(pipeline["total_stages"], 5)
        self.assertIn("unity-coplaydev", pipeline["mcps_involved"])
        self.assertIn("davinci-resolve-mcp", pipeline["mcps_involved"])


class TestUnityIvanCoplayConnector(unittest.TestCase):
    """Pruebas del connector IvanMurzak <-> CoplayDev."""

    def setUp(self):
        self.connector = UnityIvanCoplayConnector()

    def test_unified_tool_list(self):
        tools = self.connector.get_unified_tool_list()
        self.assertGreater(tools["total_shared"], 0)
        self.assertGreater(tools["total_ivan"], 0)
        self.assertGreater(tools["total_coplay"], 0)

    def test_tool_routing(self):
        result = self.connector.route_tool_call("scene-create", {"name": "test"})
        self.assertIn("primary", result)

        result = self.connector.route_tool_call("manage_vfx", {})
        self.assertEqual(result["primary"], "coplaydev")

        result = self.connector.route_tool_call("csharp-exec", {"code": "test"})
        self.assertEqual(result["primary"], "ivanmurzak")

    def test_runtime_ai_pipeline(self):
        pipeline = self.connector.get_runtime_ai_pipeline({"code": {}})
        self.assertEqual(pipeline["total_stages"], 5)
        self.assertIn("unity-ivanmurzak", pipeline["mcps_involved"])


class TestGodotUnityConnector(unittest.TestCase):
    """Pruebas del connector Godot <-> Unity."""

    def setUp(self):
        self.connector = GodotUnityConnector()

    def test_concept_translation(self):
        self.assertEqual(self.connector.translate_concept("Node", "unity"), "GameObject")
        self.assertEqual(self.connector.translate_concept("GDScript", "unity"), "C#")
        self.assertEqual(self.connector.translate_concept("Node2D", "unity"), "GameObject (2D)")

    def test_reverse_translation(self):
        self.assertEqual(self.connector.translate_concept("GameObject", "godot"), "Node")

    def test_scene_command_translation(self):
        godot_cmd = {
            "tool": "create_scene",
            "params": {"scenePath": "res://levels/test.tscn"},
        }
        unity_cmd = self.connector.translate_scene_command(godot_cmd)
        self.assertEqual(unity_cmd["tool"], "manage_scene")
        self.assertEqual(unity_cmd["action"], "create")

    def test_cross_engine_workflow(self):
        workflow = self.connector.get_cross_engine_workflow("full")
        self.assertIn("steps", workflow)
        self.assertGreater(len(workflow["steps"]), 0)
        self.assertIn("blender-mcp", workflow["engines"])


def run_all():
    suite = unittest.TestSuite()
    for test_class in [
        TestBridgeProtocol,
        TestSerializer,
        TestImg2ThreeJSConnector,
        TestDavinciResolveUnityConnector,
        TestUnityIvanCoplayConnector,
        TestGodotUnityConnector,
    ]:
        suite.addTests(unittest.TestLoader().loadTestsFromTestCase(test_class))
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    return result.wasSuccessful()


if __name__ == "__main__":
    success = run_all()
    sys.exit(0 if success else 1)
