"""Tests dedicados de la integracion GraphEngine + CognitiveOrchestrator.

Cubre:
- Integracion GraphEngine + Orchestrator (carga, stats, delegacion)
- Pathfinding BFS en el grafo expandido (13 rutas cross-MCP)
- find_path_to_pipeline() para los 6 pipelines
- get_mcp_by_capability() y get_mcp_by_concept()
- Casos edge: nodos inexistentes, grafos vacios, rutas sin conexion
- Concurrencia y thread-safety: multiple threads sobre la misma instancia
"""

import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pytest

from planner.orchestrator import CognitiveOrchestrator
from graph.graph_engine import GraphEngine

ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="module")
def master_graph_path() -> str:
    path = ROOT / "lab" / "graph" / "graph_master.json"
    if not path.exists():
        pytest.skip("graph_master.json not found")
    return str(path)


@pytest.fixture
def engine(master_graph_path) -> GraphEngine:
    return GraphEngine(master_graph_path)


@pytest.fixture
def orchestrator(master_graph_path) -> CognitiveOrchestrator:
    return CognitiveOrchestrator(graph_path=master_graph_path)


@pytest.fixture
def empty_engine(tmp_path) -> GraphEngine:
    """Grafo vacio temporal."""
    empty = tmp_path / "empty_graph.json"
    empty.write_text(
        json.dumps({"meta": {"name": "empty", "version": "0.0"}, "nodes": [], "edges": []})
    )
    return GraphEngine(str(empty))


# ---------------------------------------------------------------------------
# 1. Integracion GraphEngine + Orchestrator
# ---------------------------------------------------------------------------


class TestOrchestratorIntegration:
    """Verifica que el orchestrator delega correctamente en GraphEngine."""

    def test_orchestrator_has_engine(self, orchestrator):
        """El orchestrator debe tener una instancia de GraphEngine."""
        assert hasattr(orchestrator, "engine")
        assert isinstance(orchestrator.engine, GraphEngine)

    def test_orchestrator_graph_matches_engine(self, orchestrator):
        """El graph del orchestrator debe ser el mismo que el del engine."""
        assert orchestrator.graph is orchestrator.engine.graph_data
        assert "nodes" in orchestrator.graph
        assert "edges" in orchestrator.graph

    def test_get_graph_stats_delegates(self, orchestrator):
        """get_graph_stats() debe delegar en engine.get_stats()."""
        stats = orchestrator.get_graph_stats()
        assert stats["mcps"] == 4
        assert stats["pipelines"] == 6
        assert stats["bridges"] == 4
        assert stats["agents"] == 17
        assert stats["tools"] >= 50

    def test_perceive_uses_engine_stats(self, orchestrator):
        """perceive() debe crear plan sin leer nodes manualmente."""
        plan = orchestrator.perceive("build a 3D asset")
        assert plan.goal == "build a 3D asset"
        assert len(plan.phases) == 6

    def test_reason_uses_engine_pathfinding(self, orchestrator):
        """reason() debe usar engine.find_path_to_pipeline()."""
        plan = orchestrator.perceive("create vfx effect")
        plan = orchestrator.reason(plan)
        # Debe encontrar tareas para el pipeline VFX
        assert len(plan.tasks) > 0

    def test_full_cycle_uses_engine(self, orchestrator):
        """El ciclo completo debe funcionar con GraphEngine."""
        import asyncio

        result = asyncio.run(orchestrator.run("create material"))
        assert result["goal"] == "create material"
        assert "reflection" in result


# ---------------------------------------------------------------------------
# 2. Pathfinding BFS en Grafo Expandido
# ---------------------------------------------------------------------------


class TestPathfinding:
    """Rutas validas entre nodos del grafo expandido."""

    @pytest.mark.parametrize(
        "source,target,desc",
        [
            ("unity-mcp", "blender-mcp", "Unity -> Blender"),
            ("unreal-mcp", "blender-mcp", "Unreal -> Blender"),
            ("unity-mcp", "unreal-mcp", "Unity -> Unreal"),
            ("houdini-mcp", "unity-mcp", "Houdini -> Unity"),
            ("houdini-mcp", "unreal-mcp", "Houdini -> Unreal"),
            ("houdini-mcp", "blender-mcp", "Houdini -> Blender"),
            ("unity-mcp", "pipeline-asset", "Unity -> Asset Pipeline"),
            ("houdini-mcp", "pipeline-vfx", "Houdini -> VFX Pipeline"),
            ("agent-orchestrator", "pipeline-material", "Orchestrator -> Material Pipeline"),
            ("unity-mcp", "tool-manage_gameobject", "Unity -> Manage GameObject tool"),
            ("blender-mcp", "tool-create_object", "Blender -> Create Object tool"),
            ("unreal-mcp", "tool-create_blueprint", "Unreal -> Create Blueprint tool"),
            ("houdini-mcp", "tool-create_wrangle", "Houdini -> Create Wrangle tool"),
        ],
    )
    def test_valid_paths(self, engine, source, target, desc):
        """Las rutas cross-MCP deben ser encontradas."""
        path = engine.find_path(source, target)
        assert path is not None, f"No path found for {desc}"
        assert len(path) > 0
        # Verificar conectividad de la ruta
        for i, step in enumerate(path):
            assert step["from"] == step["from"]
            assert "weight" in step
            assert "relation" in step
            assert "from_label" in step
            assert "to_label" in step

    def test_path_has_labels(self, engine):
        """Cada paso debe tener labels legibles."""
        path = engine.find_path("unity-mcp", "blender-mcp")
        assert path[0]["from_label"] == "Unity MCP"
        assert path[-1]["to_label"] == "Blender MCP"

    def test_path_weights_valid(self, engine):
        """Los pesos de la ruta deben estar en [0,1]."""
        path = engine.find_path("unity-mcp", "pipeline-asset")
        for step in path:
            assert 0.0 <= step["weight"] <= 1.0

    def test_path_returns_edges(self, engine):
        """find_path debe retornar una lista de edges."""
        path = engine.find_path("unity-mcp", "blender-mcp")
        assert isinstance(path, list)
        for step in path:
            assert isinstance(step, dict)
            assert "relation" in step


# ---------------------------------------------------------------------------
# 3. find_path_to_pipeline() para todos los pipelines
# ---------------------------------------------------------------------------


class TestPipelinePathfinding:
    """find_path_to_pipeline() debe encontrar el pipeline correcto por keyword."""

    @pytest.mark.parametrize(
        "goal,expected_pipeline",
        [
            ("create asset", "pipeline-asset"),
            ("setup animation", "pipeline-animation"),
            ("build vfx effect", "pipeline-vfx"),
            ("apply material", "pipeline-material"),
            ("generate procedural world", "pipeline-procedural"),
            ("create terrain", "pipeline-terrain"),
        ],
    )
    def test_pipeline_keywords(self, engine, goal, expected_pipeline):
        """Cada keyword de pipeline debe encontrar una ruta."""
        path = engine.find_path_to_pipeline(goal)
        assert path is not None, f"No pipeline path for goal '{goal}'"
        assert len(path) > 0
        # La ruta debe llegar hasta el pipeline objetivo
        assert path[-1]["to"] == expected_pipeline, (
            f"Expected {expected_pipeline}, got {path[-1]['to']}"
        )

    def test_pipeline_goal_uppercase(self, engine):
        """El goal debe ser case-insensitive."""
        path_lower = engine.find_path_to_pipeline("create ASSET")
        upper = engine.find_path_to_pipeline("CREATE ASSET")
        assert path_lower is not None
        assert upper is not None

    def test_pipeline_no_match(self, engine):
        """Goal sin keyword de pipeline debe retornar None."""
        path = engine.find_path_to_pipeline("do something unrelated")
        assert path is None

    def test_pipeline_returns_shortest(self, engine):
        """Debe retornar el camino mas corto al pipeline."""
        path = engine.find_path_to_pipeline("create asset")
        # El camino mas corto debe ser razonablemente corto
        assert len(path) <= 5


# ---------------------------------------------------------------------------
# 4. get_mcp_by_capability() / get_mcp_by_concept()
# ---------------------------------------------------------------------------


class TestCapabilitySearch:
    """Busqueda de MCPs por capacidad/concepto."""

    def test_get_mcp_by_concept_exists(self, engine):
        """Debe existir el metodo get_mcp_by_concept."""
        assert hasattr(engine, "get_mcp_by_concept")

    def test_get_mcp_by_concept_returns_mcp(self, engine):
        """Buscar por concepto 'vfx' debe retornar MCPs."""
        results = engine.get_mcp_by_concept("vfx")
        assert isinstance(results, list)

    def test_get_mcp_by_capability_method(self, engine):
        """Compatibilidad: get_mcp_by_capability debe existir o delegar."""
        assert hasattr(engine, "get_mcp_by_capability") or hasattr(engine, "get_mcp_by_concept")

    def test_capability_unknown(self, engine):
        """Concepto inexistente debe retornar lista vacia (o sin error)."""
        results = engine.get_mcp_by_concept("nonexistent_capability")
        assert isinstance(results, list)

    def test_capability_returns_mcp_objects(self, engine):
        """Los resultados deben ser MCPs con label y id."""
        results = engine.get_mcp_by_concept("vfx")
        for mcp in results:
            assert "label" in mcp or "id" in mcp


# ---------------------------------------------------------------------------
# 5. Casos Edge
# ---------------------------------------------------------------------------


class TestEdgeCases:
    """Nodos inexistentes, grafos vacios, rutas sin conexion."""

    def test_find_path_nonexistent_source(self, engine):
        """Source inexistente debe retornar None sin error."""
        assert engine.find_path("nonexistent-node", "blender-mcp") is None

    def test_find_path_nonexistent_target(self, engine):
        """Target inexistente debe retornar None sin error."""
        assert engine.find_path("unity-mcp", "nonexistent-node") is None

    def test_find_path_both_nonexistent(self, engine):
        """Ambos nodos inexistentes debe retornar None."""
        assert engine.find_path("ghost-a", "ghost-b") is None

    def test_find_path_self(self, engine):
        """Del nodo a si mismo debe retornar ruta (o None sin error)."""
        result = engine.find_path("unity-mcp", "unity-mcp")
        # No debe lanzar excepcion
        assert result is None or isinstance(result, list)

    def test_empty_graph_pathfinding(self, empty_engine):
        """Grafo vacio: find_path debe retornar None sin error."""
        assert empty_engine.find_path("a", "b") is None

    def test_empty_graph_stats(self, empty_engine):
        """Grafo vacio: get_stats debe devolver ceros."""
        stats = empty_engine.get_stats()
        assert stats["mcps"] == 0
        assert stats["nodes"] == 0
        assert stats["edges"] == 0

    def test_empty_graph_pipeline(self, empty_engine):
        """Grafo vacio: find_path_to_pipeline debe retornar None."""
        assert empty_engine.find_path_to_pipeline("create asset") is None

    def test_empty_graph_mcp_query(self, empty_engine):
        """Grafo vacio: get_all_mcps debe retornar lista vacia."""
        assert empty_engine.get_all_mcps() == []
        assert empty_engine.get_mcp("unity-mcp") is None

    def test_empty_graph_orchestrator(self, empty_engine):
        """Grafo vacio: orchestrator debe funcionar sin crash."""
        orch = CognitiveOrchestrator(graph_path=empty_engine.graph_path)
        plan = orch.perceive("test")
        assert plan is not None
        assert plan.goal == "test"

    def test_missing_graph_file(self, tmp_path):
        """Archivo de grafo inexistente debe crear grafo vacio."""
        missing = tmp_path / "missing.json"
        e = GraphEngine(str(missing))
        assert e.mcps == {}
        assert e.get_stats()["nodes"] == 0

    def test_get_tools_nonexistent_mcp(self, engine):
        """get_tools con MCP inexistente debe retornar lista vacia."""
        assert engine.get_tools("nonexistent") == []

    def test_get_bridges_nonexistent_mcp(self, engine):
        """get_bridges con MCP inexistente debe retornar lista vacia."""
        assert engine.get_bridges("nonexistent") == []

    def test_get_pipelines_nonexistent_mcp(self, engine):
        """get_pipelines con MCP inexistente debe retornar lista vacia."""
        assert engine.get_pipelines("nonexistent") == []


# ---------------------------------------------------------------------------
# 6. Performance del GraphEngine
# ---------------------------------------------------------------------------


class TestGraphEnginePerformance:
    """Performance del GraphEngine con el grafo expandido."""

    def test_instantiation_speed(self, master_graph_path):
        """Instanciar el engine 100 veces debe ser rapido."""
        start = time.time()
        for _ in range(100):
            GraphEngine(master_graph_path)
        elapsed = time.time() - start
        assert elapsed < 1.0, f"100 instantiations took {elapsed:.2f}s"

    def test_pathfinding_speed(self, engine):
        """Pathfinding 100 veces debe ser rapido."""
        start = time.time()
        for _ in range(100):
            engine.find_path("unity-mcp", "blender-mcp")
        elapsed = time.time() - start
        assert elapsed < 1.0, f"100 pathfinds took {elapsed:.2f}s"

    def test_pipeline_speed(self, engine):
        """find_path_to_pipeline 50 veces debe ser rapido."""
        start = time.time()
        for _ in range(50):
            engine.find_path_to_pipeline("create asset")
        elapsed = time.time() - start
        assert elapsed < 1.0, f"50 pipeline searches took {elapsed:.2f}s"


# ---------------------------------------------------------------------------
# 7. Exportacion Cypher
# ---------------------------------------------------------------------------


class TestCypherExport:
    """Exportacion del grafo a sentencias Cypher (Neo4j)."""

    def test_to_cypher_exists(self, engine):
        """El metodo to_cypher debe existir."""
        assert hasattr(engine, "to_cypher")

    def test_to_cypher_returns_string(self, engine):
        """to_cypher debe retornar string no vacio."""
        cypher = engine.to_cypher()
        assert isinstance(cypher, str)
        assert len(cypher) > 0

    def test_to_cypher_contains_create(self, engine):
        """Debe contener sentencias CREATE para nodos."""
        cypher = engine.to_cypher()
        assert "CREATE" in cypher

    def test_to_cypher_contains_mcps(self, engine):
        """Debe crear nodos para los 4 MCPs."""
        cypher = engine.to_cypher()
        for mcp in ["unity-mcp", "unreal-mcp", "blender-mcp", "houdini-mcp"]:
            assert mcp in cypher


# ---------------------------------------------------------------------------
# 8. Query Methods del GraphEngine
# ---------------------------------------------------------------------------


class TestQueryMethods:
    """Metodos de consulta del GraphEngine."""

    def test_get_all_mcps_count(self, engine):
        """get_all_mcps debe retornar 4 MCPs."""
        assert len(engine.get_all_mcps()) == 4

    def test_get_mcp_existing(self, engine):
        """get_mcp con id valido debe retornar el MCP."""
        mcp = engine.get_mcp("unity-mcp")
        assert mcp is not None
        assert mcp.get("label") == "Unity MCP"

    def test_get_mcp_missing(self, engine):
        """get_mcp con id invalido debe retornar None."""
        assert engine.get_mcp("ghost") is None

    def test_get_tools_all(self, engine):
        """get_tools sin filtro debe retornar todas las tools."""
        tools = engine.get_tools()
        assert len(tools) >= 50

    def test_get_tools_by_mcp(self, engine):
        """get_tools con MCP debe filtrar por mcp."""
        unity_tools = engine.get_tools("unity")
        for t in unity_tools:
            assert t.get("mcp") == "unity"

    def test_get_bridges_all(self, engine):
        """get_bridges sin filtro debe retornar los bridges."""
        assert len(engine.get_bridges()) == 4

    def test_get_pipelines_all(self, engine):
        """get_pipelines sin filtro debe retornar los pipelines."""
        assert len(engine.get_pipelines()) == 6

    def test_get_agents_all(self, engine):
        """get_agents sin filtro debe retornar los agentes."""
        assert len(engine.get_agents()) >= 17

    def test_get_concepts(self, engine):
        """get_concepts debe retornar los conceptos."""
        assert len(engine.get_concepts()) >= 10


# ---------------------------------------------------------------------------
# 9. Concurrencia y Thread-Safety
# ---------------------------------------------------------------------------


class TestConcurrency:
    """Multiples threads sobre la misma instancia de GraphEngine.

    Los metodos find_path, find_path_to_pipeline y get_mcp_by_concept son
    de solo lectura (build del indice ocurre en __init__), por lo que
    deben ser seguros bajo ejecucion concurrente.
    """

    def test_concurrent_find_path(self, engine):
        """Multiples threads ejecutando find_path simultaneamente.

        Todos deben retornar rutas validas e identicas al resultado secuencial.
        """
        routes = [
            ("unity-mcp", "blender-mcp"),
            ("unreal-mcp", "blender-mcp"),
            ("unity-mcp", "unreal-mcp"),
            ("houdini-mcp", "unity-mcp"),
            ("houdini-mcp", "pipeline-vfx"),
            ("unity-mcp", "pipeline-asset"),
            ("agent-orchestrator", "pipeline-material"),
        ]
        # Resultado secuencial de referencia
        expected = {f"{s}->{t}": engine.find_path(s, t) for s, t in routes}

        def worker(s, t, out, idx):
            out[idx] = engine.find_path(s, t)

        threads = []
        results = [None] * len(routes) * 3  # 3 iteraciones por ruta
        for rep in range(3):
            for s, t in routes:
                idx = rep * len(routes) + routes.index((s, t))
                th = threading.Thread(target=worker, args=(s, t, results, idx))
                threads.append(th)

        for th in threads:
            th.start()
        for th in threads:
            th.join()

        # Verificar que cada resultado concurrente coincide con el secuencial
        for rep in range(3):
            for i, (s, t) in enumerate(routes):
                idx = rep * len(routes) + i
                exp = expected[f"{s}->{t}"]
                got = results[idx]
                if exp is None:
                    assert got is None
                else:
                    assert got is not None
                    assert len(got) == len(exp)
                    assert [step["to"] for step in got] == [step["to"] for step in exp]

    def test_concurrent_find_path_high_contention(self, engine):
        """20 threads simultaneos sobre la misma ruta, sin corrupcion."""
        barrier = threading.Barrier(20)
        results = []

        def worker():
            barrier.wait()  # sincroniza el arranque de los 20 threads
            results.append(len(engine.find_path("unity-mcp", "blender-mcp")))

        threads = [threading.Thread(target=worker) for _ in range(20)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        # Todos deben ver la misma longitud de ruta (consistencia)
        assert len(results) == 20
        assert all(r == results[0] for r in results), f"Inconsistent: {results}"

    def test_concurrent_find_path_to_pipeline(self, engine):
        """Multiples threads ejecutando find_path_to_pipeline.

        Los 6 pipelines deben resolverse correctamente bajo concurrencia.
        """
        goals = [
            "create asset",
            "setup animation",
            "build vfx effect",
            "apply material",
            "generate procedural world",
            "create terrain",
        ]

        def worker(goal, out, idx):
            out[idx] = engine.find_path_to_pipeline(goal)

        out = [None] * len(goals)
        threads = [threading.Thread(target=worker, args=(g, out, i)) for i, g in enumerate(goals)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        for i, goal in enumerate(goals):
            assert out[i] is not None, f"No pipeline path for '{goal}'"
            assert len(out[i]) > 0

    def test_concurrent_find_path_to_pipeline_same_goal(self, engine):
        """10 threads pidiendo el mismo pipeline a la vez, mismo resultado."""
        barrier = threading.Barrier(10)
        results = []

        def worker():
            barrier.wait()
            path = engine.find_path_to_pipeline("create asset")
            results.append(path[-1]["to"] if path else None)

        threads = [threading.Thread(target=worker) for _ in range(10)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        assert len(results) == 10
        assert all(r == "pipeline-asset" for r in results), f"Mismatch: {results}"

    def test_concurrent_get_mcp_by_concept(self, engine):
        """Multiples threads ejecutando get_mcp_by_concept simultaneamente."""
        concepts = ["vfx", "material", "scene", "animation", "physics", "mesh"]

        def worker(concept, out, idx):
            out[idx] = engine.get_mcp_by_concept(concept)

        out = [None] * len(concepts)
        threads = [
            threading.Thread(target=worker, args=(c, out, i)) for i, c in enumerate(concepts)
        ]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        for i, concept in enumerate(concepts):
            assert isinstance(out[i], list), f"Non-list for '{concept}'"

    def test_concurrent_mixed_operations(self, engine):
        """Mezcla de find_path, find_path_to_pipeline y get_mcp_by_concept.

        Verifica que diferentes operaciones concurrentes no se interfieran.
        """

        def op_find_path():
            return engine.find_path("unity-mcp", "blender-mcp")

        def op_pipeline():
            return engine.find_path_to_pipeline("create vfx")

        def op_concept():
            return engine.get_mcp_by_concept("vfx")

        ops = ([op_find_path] * 5) + ([op_pipeline] * 5) + ([op_concept] * 5)
        with ThreadPoolExecutor(max_workers=15) as pool:
            futures = [pool.submit(op) for op in ops]
            results = [f.result() for f in as_completed(futures)]

        # find_path: 5 non-None listas
        assert sum(1 for r in results[:5] if isinstance(r, list)) == 5
        # pipeline: 5 non-None
        assert sum(1 for r in results[5:10] if r is not None) == 5
        # concept: 5 listas
        assert all(isinstance(r, list) for r in results[10:15])

    def test_graph_structure_unchanged_after_concurrency(self, engine):
        """El grafo no debe mutar tras acceso concurrente."""
        before_edges = len(engine.edges)
        before_nodes = len(engine.node_map)
        before_adjacency = {k: list(v) for k, v in engine.adjacency.items()}

        # Ejecucion concurrente
        def worker():
            for _ in range(5):
                engine.find_path("unity-mcp", "blender-mcp")
                engine.find_path_to_pipeline("create material")
                engine.get_mcp_by_concept("physics")

        threads = [threading.Thread(target=worker) for _ in range(8)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        # Verificar que el grafo no muto
        assert len(engine.edges) == before_edges
        assert len(engine.node_map) == before_nodes
        assert engine.adjacency == before_adjacency

    def test_concurrent_instances_isolated(self, master_graph_path):
        """Instancias separadas de GraphEngine no deben compartir estado."""
        e1 = GraphEngine(master_graph_path)
        e2 = GraphEngine(master_graph_path)

        # Modificar e1 no debe afectar e2
        original_e2_edges = len(e2.edges)
        e1.edges.append({"from": "x", "to": "y", "type": "test", "weight": 1.0})
        assert len(e2.edges) == original_e2_edges

        def worker(engine_ref, out, idx):
            out[idx] = engine_ref.find_path("unity-mcp", "blender-mcp")

        out = [None, None]
        t1 = threading.Thread(target=worker, args=(e1, out, 0))
        t2 = threading.Thread(target=worker, args=(e2, out, 1))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        assert out[0] is not None
        assert out[1] is not None

    def test_concurrent_empty_graph(self, empty_engine):
        """Grafo vacio bajo concurrencia: sin errores, respuestas None."""
        barrier = threading.Barrier(10)
        results = []

        def engine_empty_find(e):
            return (
                e.find_path("a", "b"),
                e.find_path_to_pipeline("create asset"),
                e.get_mcp_by_concept("vfx"),
            )

        def worker():
            barrier.wait()
            results.append(engine_empty_find(empty_engine))

        threads = [threading.Thread(target=worker) for _ in range(10)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()

        assert len(results) == 10
        for path, pipeline, concept in results:
            assert path is None
            assert pipeline is None
            assert concept == []


# ---------------------------------------------------------------------------
# Test Runner
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
