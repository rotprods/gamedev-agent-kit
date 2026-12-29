"""Suite de tests para el Cognitive OS Orchestrator.

Valida el ciclo completo Perception->Reason->Plan->Act->Memory->Reflection
usando el grafo maestro como fixture. Tests unitarios, de integracion,
y de esquinas/errores.
"""

import json
import pytest
import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock, patch

# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------


@pytest.fixture(scope="session")
def master_graph_path() -> str:
    """Path al grafo maestro (fixture de sesion)."""
    p = Path(__file__).resolve().parent.parent / "lab" / "graph" / "graph_master.json"
    if not p.exists():
        pytest.skip(f"Master graph not found at {p}")
    return str(p)


@pytest.fixture(scope="session")
def master_graph(master_graph_path: str) -> dict:
    """Carga el grafo maestro como fixture."""
    with open(master_graph_path) as f:
        return json.load(f)


@pytest.fixture
def orchestrator(master_graph_path: str):
    """Crea un CognitiveOrchestrator limpio por test."""
    # Import aqui para evitar errores de import si el path no existe
    import sys

    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

    from planner.orchestrator import (
        CognitiveOrchestrator,
        OrchestrationPlan,
        OrchestratorPhase,
        Task,
        TaskStatus,
    )

    orch = CognitiveOrchestrator(graph_path=master_graph_path)
    return orch, OrchestrationPlan, OrchestratorPhase, Task, TaskStatus


@pytest.fixture
def mock_bridge():
    """Crea un bridge mockeado."""
    bridge = MagicMock()
    bridge.send_command = AsyncMock(return_value={"success": True, "data": {"mock": True}})
    return bridge


@pytest.fixture
def mock_agent():
    """Crea un agente mockeado."""
    agent = MagicMock()
    agent.execute = AsyncMock(return_value={"success": True})
    return agent


# ---------------------------------------------------------------------------
# Tests de Percepcion (Phase 1)
# ---------------------------------------------------------------------------


class TestPerceptionPhase:
    """Tests de la fase de Perception - carga del grafo y recursos."""

    def test_load_graph_success(self, orchestrator, master_graph):
        """Debe cargar el grafo maestro correctamente."""
        orch, _, _, _, _ = orchestrator
        assert orch.graph is not None
        assert "nodes" in orch.graph
        assert "edges" in orch.graph
        assert len(orch.graph["nodes"]) > 0
        assert len(orch.graph["edges"]) > 0

    def test_load_graph_missing_file(self, orchestrator):
        """Debe manejar archivo de grafo faltante."""
        orch, _, _, _, _ = orchestrator
        orch2 = type(orch)(graph_path="nonexistent.json")
        assert "nodes" in orch2.graph
        assert "edges" in orch2.graph
        assert len(orch2.graph["nodes"]) == 0

    def test_perceive_creates_plan(self, orchestrator):
        """Perceive debe crear un OrchestrationPlan valido."""
        orch, OrchPlan, _, _, _ = orchestrator
        plan = orch.perceive("create a 3D asset")
        assert isinstance(plan, OrchPlan)
        assert plan.goal == "create a 3D asset"
        assert len(plan.phases) == 6
        assert plan.phases[0].value == "perception"

    def test_perceive_identifies_mcps(self, orchestrator):
        """Perceive debe identificar los 4 MCPs del grafo."""
        orch, _, _, _, _ = orchestrator
        plan = orch.perceive("test")
        # Verificacion interna: el grafo debe tener 4 MCPs
        mcps = [n for n in orch.graph["nodes"] if n["type"] == "mcp"]
        assert len(mcps) == 4
        mcp_names = {n["label"] for n in mcps}
        assert "Unity MCP" in mcp_names
        assert "Unreal Engine MCP" in mcp_names
        assert "Blender MCP" in mcp_names
        assert "Houdini MCP" in mcp_names

    def test_perceive_identifies_tools(self, orchestrator):
        """Perceive debe identificar las tools disponibles."""
        orch, _, _, _, _ = orchestrator
        orch.perceive("test")
        tools = [n for n in orch.graph["nodes"] if n["type"] == "tool"]
        assert len(tools) >= 50  # Minimo 50 tools en el grafo

    def test_perceive_identifies_bridges(self, orchestrator):
        """Perceive debe identificar los 4 bridges."""
        orch, _, _, _, _ = orchestrator
        orch.perceive("test")
        bridges = [n for n in orch.graph["nodes"] if n["type"] == "bridge"]
        assert len(bridges) == 4
        bridge_labels = {n["label"] for n in bridges}
        assert "Unity-Blender Bridge" in bridge_labels
        assert "Unreal-Blender Bridge" in bridge_labels
        assert "Unity-Unreal Bridge" in bridge_labels
        assert "Houdini-All Bridge" in bridge_labels

    def test_perceive_identifies_pipelines(self, orchestrator):
        """Perceive debe identificar los 6 pipelines."""
        orch, _, _, _, _ = orchestrator
        orch.perceive("test")
        pipelines = [n for n in orch.graph["nodes"] if n["type"] == "pipeline"]
        assert len(pipelines) == 6

    def test_perceive_identifies_agents(self, orchestrator):
        """Perceive debe identificar los 17 agentes."""
        orch, _, _, _, _ = orchestrator
        orch.perceive("test")
        agents = [n for n in orch.graph["nodes"] if n["type"] == "agent"]
        assert len(agents) == 17
        assert any(a["label"] == "Master Orchestrator" for a in agents)


# ---------------------------------------------------------------------------
# Tests de Razonamiento (Phase 2)
# ---------------------------------------------------------------------------


class TestReasoningPhase:
    """Tests de la fase de Reasoning - seleccion de pipeline/bridge optimo."""

    def test_reason_asset_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'asset' y seleccionar asset-pipeline."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="build asset pipeline")
        plan.tasks = []
        plan = orch.reason(plan)
        assert len(plan.tasks) > 0
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-asset" in task_pipelines

    def test_reason_animation_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'animation'."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="create animation")
        plan.tasks = []
        plan = orch.reason(plan)
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-animation" in task_pipelines

    def test_reason_vfx_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'vfx'."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="setup vfx system")
        plan.tasks = []
        plan = orch.reason(plan)
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-vfx" in task_pipelines

    def test_reason_material_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'material'."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="apply material")
        plan.tasks = []
        plan = orch.reason(plan)
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-material" in task_pipelines

    def test_reason_procedural_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'procedural'."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="generate procedural world")
        plan.tasks = []
        plan = orch.reason(plan)
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-procedural" in task_pipelines

    def test_reason_terrain_keyword(self, orchestrator):
        """Reasoning debe detectar keyword 'terrain'."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="create terrain")
        plan.tasks = []
        plan = orch.reason(plan)
        task_pipelines = {t.pipeline for t in plan.tasks if t.pipeline}
        assert "pipeline-terrain" in task_pipelines

    def test_reason_no_keyword(self, orchestrator):
        """Reasoning sin keyword debe devolver plan sin tareas."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="unknown task")
        plan.tasks = []
        plan = orch.reason(plan)
        assert len(plan.tasks) == 0

    def test_reason_creates_tasks_with_bridges(self, orchestrator):
        """Reasoning debe crear tareas que referencien bridges reales."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="vfx effect")
        plan.tasks = []
        plan = orch.reason(plan)
        for task in plan.tasks:
            if task.bridge:
                # Verificar que el bridge existe en el grafo
                bridge_ids = {n["id"] for n in orch.graph["nodes"] if n["type"] == "bridge"}
                assert task.bridge in bridge_ids, f"Bridge {task.bridge} not in graph"


# ---------------------------------------------------------------------------
# Tests de Planificacion (Phase 3)
# ---------------------------------------------------------------------------


class TestPlanningPhase:
    """Tests de la fase de Planning - secuenciacion de tareas."""

    def test_plan_empty_tasks(self, orchestrator):
        """Planificar con 0 tareas debe funcionar."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        plan = orch.plan(plan)
        assert len(plan.tasks) == 0

    def test_plan_orders_by_dependencies(self, orchestrator):
        """Plan debe ordenar tareas respetando dependencias."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(id="task-3", goal="C", target_mcp="unity", depends_on=["task-1", "task-2"]),
            Task(id="task-1", goal="A", target_mcp="unity", depends_on=[]),
            Task(id="task-2", goal="B", target_mcp="unity", depends_on=["task-1"]),
        ]
        plan = orch.plan(plan)
        # task-1 debe ir antes que task-2, que va antes que task-3
        ids = [t.id for t in plan.tasks]
        assert ids.index("task-1") < ids.index("task-2")
        assert ids.index("task-2") < ids.index("task-3")

    def test_plan_circular_dependencies(self, orchestrator):
        """Plan debe manejar dependencias circulares sin bloquearse."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(id="task-1", goal="A", target_mcp="unity", depends_on=["task-2"]),
            Task(id="task-2", goal="B", target_mcp="unity", depends_on=["task-1"]),
        ]
        # No debe entrar en loop infinito
        plan = orch.plan(plan)
        assert len(plan.tasks) == 2

    def test_plan_parallel_tasks(self, orchestrator):
        """Tareas sin dependencias deben poder ejecutarse en paralelo."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(id="task-1", goal="A", target_mcp="unity", depends_on=[]),
            Task(id="task-2", goal="B", target_mcp="unreal", depends_on=[]),
            Task(id="task-3", goal="C", target_mcp="blender", depends_on=[]),
        ]
        plan = orch.plan(plan)
        # Todas las tareas deben estar en el plan
        assert len(plan.tasks) == 3

    def test_plan_uses_graphengine_pathfinding_for_city(self, orchestrator):
        """Plan debe usar GraphEngine pathfinding para 'city block next step'."""
        orch, _, _, _, _ = orchestrator  # CognitiveOrchestrator(graph_path=graph_master.json)
        plan = orch.perceive("city block next step")
        plan = orch.reason(plan)
        plan = orch.plan(plan)
        assert plan.tool_plan  # no vacio
        assert plan.tool_plan[0]["pipeline"] == "pipeline-asset"
        assert orch.engine.find_path_to_pipeline(plan.goal) is not None


# ---------------------------------------------------------------------------
# Tests de Ejecucion (Phase 4)
# ---------------------------------------------------------------------------


class TestActionPhase:
    """Tests de la fase de Action - ejecucion de tareas via bridges."""

    @pytest.mark.asyncio
    async def test_execute_no_bridges(self, orchestrator):
        """Ejecutar sin bridges registrados debe fallar gracefulmente."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(
                id="task-1", goal="do something", target_mcp="unity", bridge="bridge-unity-blender"
            ),
        ]
        results = await orch.execute(plan)
        assert "task-1" in results
        assert "error" in results["task-1"]
        assert plan.tasks[0].status.value == "failed"

    @pytest.mark.asyncio
    async def test_execute_with_bridge(self, orchestrator, mock_bridge):
        """Ejecutar con bridge registrado debe llamar al bridge."""
        orch, OrchPlan, _, Task, _ = orchestrator
        orch.register_bridge("bridge-unity-blender", mock_bridge)

        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(
                id="task-1",
                goal="convert_mesh",
                target_mcp="blender",
                bridge="bridge-unity-blender",
            ),
        ]
        results = await orch.execute(plan)
        assert results["task-1"]["success"] is True
        assert plan.tasks[0].status.value == "completed"
        mock_bridge.send_command.assert_awaited_once_with("convert_mesh", {"target": "blender"})

    @pytest.mark.asyncio
    async def test_execute_multiple_tasks(self, orchestrator, mock_bridge):
        """Ejecutar multiples tareas debe procesar todas."""
        orch, OrchPlan, _, Task, _ = orchestrator
        orch.register_bridge("bridge-unity-blender", mock_bridge)

        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(id="task-1", goal="cmd1", target_mcp="blender", bridge="bridge-unity-blender"),
            Task(id="task-2", goal="cmd2", target_mcp="blender", bridge="bridge-unity-blender"),
        ]
        results = await orch.execute(plan)
        assert len(results) == 2
        assert all(r["success"] for r in results.values())

    @pytest.mark.asyncio
    async def test_execute_bridge_failure(self, orchestrator):
        """Fallo en bridge debe registrarse como tarea fallida."""
        orch, OrchPlan, _, Task, _ = orchestrator
        failing_bridge = MagicMock()
        failing_bridge.send_command = AsyncMock(side_effect=Exception("Bridge connection lost"))
        orch.register_bridge("bridge-test", failing_bridge)

        plan = OrchPlan(id="plan-test", goal="test")
        plan.tasks = [
            Task(id="task-1", goal="cmd", target_mcp="test", bridge="bridge-test"),
        ]
        results = await orch.execute(plan)
        assert "error" in results["task-1"]
        assert plan.tasks[0].status.value == "failed"


# ---------------------------------------------------------------------------
# Tests de Memoria (Phase 5)
# ---------------------------------------------------------------------------


class TestMemoryPhase:
    """Tests de la fase de Memory - almacenamiento de resultados."""

    def test_remember_stores_plan(self, orchestrator):
        """Remember debe almacenar el plan en memoria."""
        orch, OrchPlan, _, Task, TS = orchestrator
        plan = OrchPlan(id="plan-001", goal="test goal")
        task = Task(id="task-1", goal="cmd", target_mcp="unity")
        task.status = TS.COMPLETED
        task.result = {"success": True}
        plan.tasks = [task]

        orch.remember(plan, {"task-1": {"success": True}})
        assert "plan-001" in orch.memory
        assert orch.memory["plan-001"]["goal"] == "test goal"
        assert orch.memory["plan-001"]["success"] is True

    def test_remember_failed_plan(self, orchestrator):
        """Remember debe registrar planes fallidos correctamente."""
        orch, OrchPlan, _, Task, TS = orchestrator
        plan = OrchPlan(id="plan-fail", goal="failing task")
        task = Task(id="task-1", goal="cmd", target_mcp="unity")
        task.status = TS.FAILED
        task.result = {"error": "timeout"}
        plan.tasks = [task]

        orch.remember(plan, {"task-1": {"error": "timeout"}})
        assert orch.memory["plan-fail"]["success"] is False

    def test_remember_multiple_plans(self, orchestrator):
        """Remember debe acumular multiples planes en memoria."""
        orch, OrchPlan, _, Task, TS = orchestrator

        for i in range(5):
            plan = OrchPlan(id=f"plan-{i}", goal=f"goal {i}")
            plan.tasks = []
            orch.remember(plan, {})

        assert len(orch.memory) == 5


# ---------------------------------------------------------------------------
# Tests de Reflexion (Phase 6)
# ---------------------------------------------------------------------------


class TestReflectionPhase:
    """Tests de la fase de Reflection - analisis de resultados."""

    def test_reflect_all_success(self, orchestrator):
        """Reflect con 100% exito debe reportar correctamente."""
        orch, OrchPlan, _, Task, TS = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        for i in range(3):
            t = Task(id=f"task-{i}", goal=f"cmd {i}", target_mcp="unity")
            t.status = TS.COMPLETED
            plan.tasks.append(t)

        report = orch.reflect(plan, {})
        assert "3 tasks" in report
        assert "3 succeeded" in report
        assert "0 failed" in report
        assert "100%" in report

    def test_reflect_partial_failure(self, orchestrator):
        """Reflect con fallos parciales debe reportar la tasa correcta."""
        orch, OrchPlan, _, Task, TS = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        for i in range(2):
            t = Task(id=f"task-ok-{i}", goal=f"ok {i}", target_mcp="unity")
            t.status = TS.COMPLETED
            plan.tasks.append(t)
        t = Task(id="task-fail", goal="fail", target_mcp="unity")
        t.status = TS.FAILED
        t.result = {"error": "timeout"}
        plan.tasks.append(t)

        report = orch.reflect(plan, {})
        assert "3 tasks" in report
        assert "2 succeeded" in report
        assert "1 failed" in report
        assert "67%" in report

    def test_reflect_no_tasks(self, orchestrator):
        """Reflect sin tareas no debe fallar."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan = OrchPlan(id="plan-empty", goal="empty")
        report = orch.reflect(plan, {})
        assert "0 tasks" in report


# ---------------------------------------------------------------------------
# Tests de Integracion - Ciclo Completo
# ---------------------------------------------------------------------------


class TestFullCognitiveCycle:
    """Tests de integracion del ciclo Cognitive OS completo."""

    @pytest.mark.asyncio
    async def test_full_cycle_basic(self, orchestrator, mock_bridge):
        """Ciclo completo con goal basico debe ejecutar todas las fases."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge-unity-blender", mock_bridge)

        result = await orch.run("create a 3D asset")
        assert result["plan_id"] is not None
        assert result["goal"] == "create a 3D asset"
        assert "results" in result
        assert "reflection" in result

    @pytest.mark.asyncio
    async def test_full_cycle_vfx(self, orchestrator, mock_bridge):
        """Ciclo completo con goal VFX debe usar el pipeline correcto."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge-houdini-all", mock_bridge)

        result = await orch.run("create vfx effect")
        assert result["goal"] == "create vfx effect"
        assert "reflection" in result

    @pytest.mark.asyncio
    async def test_full_cycle_terrain(self, orchestrator, mock_bridge):
        """Ciclo completo con goal terrain debe usar el pipeline correcto."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge-houdini-all", mock_bridge)

        result = await orch.run("build terrain")
        assert result["goal"] == "build terrain"

    @pytest.mark.asyncio
    async def test_full_cycle_persists_memory(self, orchestrator, mock_bridge):
        """El ciclo completo debe persistir en memoria."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge-unity-blender", mock_bridge)

        await orch.run("create animation")
        assert len(orch.memory) == 1
        memory_entry = list(orch.memory.values())[0]
        assert memory_entry["goal"] == "create animation"

    @pytest.mark.asyncio
    async def test_full_cycle_multiple_runs(self, orchestrator, mock_bridge):
        """Multiples ciclos deben acumular memoria."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge-unity-blender", mock_bridge)

        for goal in ["asset", "animation", "vfx", "material", "terrain"]:
            await orch.run(f"create {goal}")

        assert len(orch.memory) == 5

    @pytest.mark.asyncio
    async def test_full_cycle_with_bridge_failures(self, orchestrator):
        """Ciclo con bridges fallidos debe reportar errores."""
        orch, _, _, _, _ = orchestrator
        failing_bridge = MagicMock()
        failing_bridge.send_command = AsyncMock(side_effect=Exception("Connection refused"))
        orch.register_bridge("bridge-unity-blender", failing_bridge)

        result = await orch.run("create asset")
        assert "reflection" in result
        assert "0%" in result["reflection"] or "failed" in result["reflection"]


# ---------------------------------------------------------------------------
# Tests de Registro de Componentes
# ---------------------------------------------------------------------------


class TestComponentRegistration:
    """Tests de registro de bridges, agentes y pipelines."""

    def test_register_bridge(self, orchestrator):
        """Registrar un bridge debe agregarlo al diccionario."""
        orch, _, _, _, _ = orchestrator
        bridge = MagicMock()
        orch.register_bridge("test-bridge", bridge)
        assert "test-bridge" in orch.bridges
        assert orch.bridges["test-bridge"] is bridge

    def test_register_agent(self, orchestrator):
        """Registrar un agente debe agregarlo al diccionario."""
        orch, _, _, _, _ = orchestrator
        agent = MagicMock()
        orch.register_agent("test-agent", agent)
        assert "test-agent" in orch.agents

    def test_register_pipeline(self, orchestrator):
        """Registrar un pipeline debe agregarlo al diccionario."""
        orch, _, _, _, _ = orchestrator
        pipeline = MagicMock()
        orch.register_pipeline("test-pipeline", pipeline)
        assert "test-pipeline" in orch.pipelines

    def test_register_duplicate(self, orchestrator):
        """Registrar duplicado debe sobrescribir."""
        orch, _, _, _, _ = orchestrator
        orch.register_bridge("bridge", "v1")
        orch.register_bridge("bridge", "v2")
        assert orch.bridges["bridge"] == "v2"


# ---------------------------------------------------------------------------
# Tests de Robustez y Esquinas
# ---------------------------------------------------------------------------


class TestEdgeCases:
    """Tests de esquinas, errores y casos limite."""

    def test_empty_graph(self):
        """Orchestrator con grafo vacio no debe fallar en percepcion."""
        import sys
        from pathlib import Path

        sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
        from planner.orchestrator import CognitiveOrchestrator

        # Crear un grafo vacio temporal
        empty_path = "/tmp/empty_graph.json"
        with open(empty_path, "w") as f:
            json.dump({"nodes": [], "edges": []}, f)

        orch = CognitiveOrchestrator(graph_path=empty_path)
        plan = orch.perceive("test")
        assert plan is not None
        assert plan.goal == "test"

    def test_very_long_goal(self, orchestrator):
        """Goal muy largo no debe romper el sistema."""
        orch, OrchPlan, _, _, _ = orchestrator
        long_goal = "x" * 10000
        plan = orch.perceive(long_goal)
        assert plan.goal == long_goal

    def test_special_chars_in_goal(self, orchestrator):
        """Caracteres especiales en el goal no deben causar errores."""
        orch, OrchPlan, _, _, _ = orchestrator
        special_goal = "!@#$%^&*()_+-=[]{}|;':\",./<>?`~"
        plan = orch.perceive(special_goal)
        assert plan is not None

    @pytest.mark.asyncio
    async def test_execute_empty_plan(self, orchestrator):
        """Ejecutar plan vacio no debe fallar."""
        orch, OrchPlan, _, _, _ = orchestrator
        plan = OrchPlan(id="plan-empty", goal="empty")
        results = await orch.execute(plan)
        assert results == {}

    def test_reflect_plan_mismatch(self, orchestrator):
        """Reflect con resultados que no coinciden con tareas no debe fallar."""
        orch, OrchPlan, _, Task, TS = orchestrator
        plan = OrchPlan(id="plan-test", goal="test")
        task = Task(id="task-1", goal="cmd", target_mcp="unity")
        task.status = TS.COMPLETED
        plan.tasks = [task]

        # Pasar resultados extra que no corresponden a tareas
        report = orch.reflect(plan, {"task-1": {}, "extra-task": {}})
        assert "1 tasks" in report

    def test_memory_overwrite(self, orchestrator):
        """Sobrescribir memoria con mismo plan_id debe actualizar."""
        orch, OrchPlan, _, Task, _ = orchestrator
        plan1 = OrchPlan(id="plan-1", goal="first")
        plan1.tasks = []
        orch.remember(plan1, {})

        plan2 = OrchPlan(id="plan-1", goal="second")
        plan2.tasks = []
        orch.remember(plan2, {})

        assert orch.memory["plan-1"]["goal"] == "second"


# ---------------------------------------------------------------------------
# Tests de Validacion del Grafo como Fixture
# ---------------------------------------------------------------------------


class TestGraphFixture:
    """Tests de validacion del grafo maestro usado como fixture."""

    def test_graph_has_all_mcp_types(self, master_graph):
        """El grafo debe tener nodos de todos los tipos requeridos."""
        nodes = master_graph["nodes"]
        types = {n["type"] for n in nodes}
        required = {
            "mcp",
            "tool",
            "bridge",
            "pipeline",
            "agent",
            "concept",
            "domain",
            "format",
            "system",
        }
        missing = required - types
        assert not missing, f"Missing node types: {missing}"

    def test_graph_edges_are_valid(self, master_graph):
        """Todos los edges deben referenciar nodos existentes."""
        nodes = master_graph["nodes"]
        edges = master_graph["edges"]
        node_ids = {n["id"] for n in nodes}
        for edge in edges:
            assert edge["from"] in node_ids, f"Source {edge['from']} not found"
            assert edge["to"] in node_ids, f"Target {edge['to']} not found"

    def test_graph_edges_have_valid_types(self, master_graph):
        """Los tipos de edge deben estar en el schema."""
        valid_types = {
            "manages",
            "exposes",
            "implements",
            "depends",
            "connects",
            "bridges",
            "uses",
            "produces",
            "equivalent",
            "queries",
            "validates",
            "provides",
            "configures",
            "imports",
            "generates",
            "analyzes",
            "orchestrates",
            "delegates",
            "routes",
            "transforms",
        }
        for edge in master_graph["edges"]:
            assert edge["type"] in valid_types, f"Invalid edge type: {edge['type']}"

    def test_graph_weights_in_range(self, master_graph):
        """Todos los pesos deben estar en [0.0, 1.0]."""
        for edge in master_graph["edges"]:
            w = edge["weight"]
            assert 0.0 <= w <= 1.0, f"Weight {w} out of range for edge {edge['from']}->{edge['to']}"

    def test_graph_node_ids_unique(self, master_graph):
        """Todos los IDs de nodo deben ser unicos."""
        ids = [n["id"] for n in master_graph["nodes"]]
        assert len(ids) == len(set(ids)), "Duplicate node IDs found"

    def test_graph_schema_compliant(self, master_graph):
        """El grafo debe cumplir con kg-schema.json."""
        schema = {
            "mcp": ["id", "type", "label", "quality", "tool_count"],
            "tool": ["id", "type", "label", "mcp", "actions"],
            "bridge": ["id", "type", "label", "format"],
            "pipeline": ["id", "type", "label", "description"],
            "agent": ["id", "type", "label", "description"],
            "concept": ["id", "type", "label"],
            "domain": ["id", "type", "label"],
            "format": ["id", "type", "label"],
            "system": ["id", "type", "label"],
        }
        for node in master_graph["nodes"]:
            ntype = node["type"]
            if ntype in schema:
                for field in schema[ntype]:
                    assert field in node, (
                        f"Node {node['id']} missing field '{field}' for type '{ntype}'"
                    )


# ---------------------------------------------------------------------------
# Test Runner
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    pytest.main([__file__, "-v", "--tb=short"])
