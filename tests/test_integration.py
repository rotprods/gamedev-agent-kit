"""Tests de integracion: bridges, pipelines, y ciclo completo del ecosistema."""

import json
import sys
import importlib.util
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def import_module_from_path(path: str, module_name: str):
    full_path = str(ROOT / path)
    if not Path(full_path).exists():
        pytest.skip(f"File not found: {full_path}")
    spec = importlib.util.spec_from_file_location(module_name, full_path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def master_graph():
    path = ROOT / "lab" / "graph" / "graph_master.json"
    if not path.exists():
        pytest.skip("Master graph not found")
    with open(path) as f:
        return json.load(f)


@pytest.fixture(scope="module")
def complete_graph():
    path = ROOT / "lab" / "graph" / "graph_complete.json"
    if not path.exists():
        pytest.skip("Complete graph not found")
    with open(path) as f:
        return json.load(f)


@pytest.fixture
def orchestrator():
    from planner.orchestrator import CognitiveOrchestrator

    return CognitiveOrchestrator(graph_path=str(ROOT / "lab" / "graph" / "graph_master.json"))


# ---------------------------------------------------------------------------
# Bridge Protocol Tests
# ---------------------------------------------------------------------------


class TestBridgeProtocol:
    def test_bridge_protocol_file_exists(self):
        assert (ROOT / "lab/bridges/middleware/bridge_protocol.py").exists()

    def test_bridge_message_has_required_fields(self):
        mod = import_module_from_path(
            "lab/bridges/middleware/bridge_protocol.py", "bridge_protocol"
        )
        assert hasattr(mod, "BridgeMessage")
        assert hasattr(mod, "MCPId")
        assert hasattr(mod, "OperationType")

    def test_bridge_message_serialization(self):
        mod = import_module_from_path(
            "lab/bridges/middleware/bridge_protocol.py", "bridge_protocol"
        )
        msg = mod.BridgeMessage(
            source=mod.MCPId.UNITY_COPLAYDEV,
            target=mod.MCPId.BLENDER,
            operation=mod.OperationType.ASSET_CONVERT,
        )
        json_str = msg.to_json()
        parsed = mod.BridgeMessage.from_json(json_str)
        assert parsed.source == mod.MCPId.UNITY_COPLAYDEV


class TestAssetSerializer:
    def test_serializer_file_exists(self):
        assert (ROOT / "lab/bridges/middleware/serializer.py").exists()

    def test_serializer_has_convert(self):
        try:
            mod = import_module_from_path("lab/bridges/middleware/serializer.py", "serializer")
            assert hasattr(mod, "convert_format") or hasattr(mod, "AssetSerializer")
        except ImportError:
            pytest.skip("Serializer has relative imports - cannot test via direct import")


class TestConnectors:
    def _load_connector(self, rel_path: str, class_name: str):
        full = ROOT / rel_path
        if not full.exists():
            pytest.skip(f"Connector not found: {full}")
        mod = import_module_from_path(rel_path, class_name)
        return getattr(mod, class_name)()

    @pytest.mark.asyncio
    async def test_unity_blender_connector(self):
        conn = self._load_connector(
            "lab/bridges/unity-blender/connector.py", "UnityBlenderConnector"
        )
        await conn.connect()
        r = await conn.send_command("convert_material", {"material": {"_MainTex": "tex.png"}})
        assert r["success"]
        await conn.disconnect()

    @pytest.mark.asyncio
    async def test_unreal_blender_connector(self):
        conn = self._load_connector(
            "lab/bridges/unreal-blender/connector.py", "UnrealBlenderConnector"
        )
        await conn.connect()
        r = await conn.send_command("convert_skeletal_mesh", {"bones": 50})
        assert not r["success"]
        assert "not implemented" in r["error"]
        await conn.disconnect()

    @pytest.mark.asyncio
    async def test_unity_unreal_connector(self):
        conn = self._load_connector("lab/bridges/unity-unreal/connector.py", "UnityUnrealConnector")
        await conn.connect()
        r = await conn.send_command(
            "translate_script", {"code": "transform.position = new Vector3(0,0,0);"}
        )
        assert r["success"]
        assert "GetActorLocation" in r["data"]["translated_code"]
        await conn.disconnect()

    @pytest.mark.asyncio
    async def test_houdini_connector(self):
        conn = self._load_connector(
            "lab/bridges/houdini-bridge/connector.py", "HoudiniBridgeConnector"
        )
        await conn.connect()
        r = await conn.send_command("convert_vex_to_hlsl", {"vex_code": "@Cd = set(1,0,0);"})
        assert not r["success"]
        assert "not implemented" in r["error"]
        await conn.disconnect()

    def test_smoothness_becomes_roughness(self):
        conn = self._load_connector(
            "lab/bridges/unity-blender/connector.py", "UnityBlenderConnector"
        )
        out = conn.convert_material({"_Smoothness": 0.8, "_Color": [1, 0, 0], "_MainTex": "a.png"})
        assert out == {"Base Color": "a.png", "Roughness": 0.2}

    @pytest.mark.asyncio
    async def test_unknown_command(self):
        conn = self._load_connector(
            "lab/bridges/unity-blender/connector.py", "UnityBlenderConnector"
        )
        await conn.connect()
        r = await conn.send_command("nonexistent", {})
        assert not r["success"]
        await conn.disconnect()

    @pytest.mark.asyncio
    async def test_not_connected(self):
        conn = self._load_connector(
            "lab/bridges/unity-blender/connector.py", "UnityBlenderConnector"
        )
        r = await conn.send_command("convert_mesh", {})
        assert not r["success"]


# ---------------------------------------------------------------------------
# Pipeline Tests
# ---------------------------------------------------------------------------


class TestProductionPipelines:
    def test_pipeline_dirs_exist(self):
        pipelines_dir = ROOT / "docs" / "pipelines"
        dirs = [d.name for d in pipelines_dir.iterdir() if d.is_dir() and d.name != "diagrams"]
        assert len(dirs) >= 6

    def test_core_pipelines_have_readmes(self):
        pipelines_dir = ROOT / "docs" / "pipelines"
        for p in [
            "asset-pipeline",
            "animation-pipeline",
            "vfx-pipeline",
            "material-pipeline",
            "procedural-pipeline",
            "terrain-pipeline",
        ]:
            assert (pipelines_dir / p / "README.md").exists(), f"Missing README for {p}"

    def test_pipeline_readmes_contain_mermaid(self):
        pipelines_dir = ROOT / "docs" / "pipelines"
        for p in [
            "asset-pipeline",
            "animation-pipeline",
            "vfx-pipeline",
            "material-pipeline",
            "procedural-pipeline",
            "terrain-pipeline",
        ]:
            content = (pipelines_dir / p / "README.md").read_text()
            assert "```mermaid" in content, f"{p} missing Mermaid"

    def test_pipeline_readmes_contain_steps(self):
        pipelines_dir = ROOT / "docs" / "pipelines"
        for p in [
            "asset-pipeline",
            "animation-pipeline",
            "vfx-pipeline",
            "material-pipeline",
            "procedural-pipeline",
            "terrain-pipeline",
        ]:
            content = (pipelines_dir / p / "README.md").read_text()
            assert "## Steps" in content or "### Steps" in content, f"{p} missing Steps"

    def test_pipeline_readmes_have_tool_refs(self):
        pipelines_dir = ROOT / "docs" / "pipelines"
        for p in [
            "asset-pipeline",
            "animation-pipeline",
            "vfx-pipeline",
            "material-pipeline",
            "procedural-pipeline",
            "terrain-pipeline",
        ]:
            content = (pipelines_dir / p / "README.md").read_text()
            assert "MCP" in content, f"{p} missing MCP references"

    def test_material_pipeline_has_mapping(self):
        content = (ROOT / "docs/pipelines/material-pipeline/README.md").read_text()
        assert "Base Color" in content


# ---------------------------------------------------------------------------
# Graph Consistency Tests
# ---------------------------------------------------------------------------


class TestGraphConsistency:
    def test_master_graph_mcps(self, master_graph):
        mcps = {n["id"] for n in master_graph["nodes"] if n["type"] == "mcp"}
        assert "unity-mcp" in mcps
        assert "unreal-mcp" in mcps
        assert "blender-mcp" in mcps
        assert "houdini-mcp" in mcps

    def test_master_graph_has_all_edge_types(self, master_graph):
        edge_types = {e["type"] for e in master_graph["edges"]}
        required = {"manages", "exposes", "implements", "depends", "connects", "uses"}
        missing = required - edge_types
        assert not missing, f"Missing edge types: {missing}"

    def test_graph_complete_has_mcps(self, complete_graph):
        if isinstance(complete_graph, dict):
            mcps = complete_graph.get("mcp_nodes", {})
            if isinstance(mcps, dict):
                assert len(mcps) >= 4
            elif isinstance(mcps, list):
                assert len(mcps) >= 4


# ---------------------------------------------------------------------------
# Ecosystem Integration Tests
# ---------------------------------------------------------------------------


class TestEcosystemIntegration:
    @pytest.mark.asyncio
    async def test_orchestrator_full_cycle(self, orchestrator):
        result = await orchestrator.run("create material")
        assert result["goal"] == "create material"
        assert "reflection" in result

    @pytest.mark.asyncio
    async def test_orchestrator_vfx_cycle(self, orchestrator):
        result = await orchestrator.run("setup vfx system")
        assert result["goal"] == "setup vfx system"

    def test_all_bridges_have_connectors(self):
        for c in [
            ROOT / "lab/bridges/unity-blender/connector.py",
            ROOT / "lab/bridges/unreal-blender/connector.py",
            ROOT / "lab/bridges/unity-unreal/connector.py",
            ROOT / "lab/bridges/houdini-bridge/connector.py",
        ]:
            assert c.exists(), f"Missing connector: {c}"

    def test_all_bridge_readmes_exist(self):
        for r in [
            ROOT / "lab/bridges/unity-blender/README.md",
            ROOT / "lab/bridges/unreal-blender/README.md",
            ROOT / "lab/bridges/unity-unreal/README.md",
            ROOT / "lab/bridges/houdini-bridge/README.md",
        ]:
            assert r.exists(), f"Missing README: {r}"

    def test_orchestrator_imports_cleanly(self):
        import importlib

        mod = importlib.import_module("planner.orchestrator")
        assert hasattr(mod, "CognitiveOrchestrator")


# ---------------------------------------------------------------------------
# Performance Tests
# ---------------------------------------------------------------------------


class TestPerformance:
    def test_orchestrator_instantiation_speed(self):
        from planner.orchestrator import CognitiveOrchestrator

        start = time.time()
        for _ in range(100):
            CognitiveOrchestrator(graph_path=str(ROOT / "lab" / "graph" / "graph_master.json"))
        assert time.time() - start < 0.5

    def test_validation_speed(self):
        from graph import VALIDATOR

        start = time.time()
        for _ in range(10):
            VALIDATOR.validate_graph(str(ROOT / "lab" / "graph" / "graph_master.json"))
        assert time.time() - start < 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
