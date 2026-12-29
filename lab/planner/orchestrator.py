"""Cognitive OS Orchestrator: Central orchestration layer for the GameDev Agent Kit.

Orquesta los 4 MCPs, bridges, pipelines y agentes especializados.
Implementa el patron Cognitive OS: Perception -> Reasoning -> Action -> Memory -> Reflection.
"""

import logging
from enum import Enum
from dataclasses import dataclass, field
from typing import Any

logger = logging.getLogger("cognitive-os-orchestrator")


class OrchestratorPhase(Enum):
    PERCEPTION = "perception"
    REASONING = "reasoning"
    PLANNING = "planning"
    ACTION = "action"
    MEMORY = "memory"
    REFLECTION = "reflection"


class TaskStatus(Enum):
    PENDING = "pending"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    FAILED = "failed"
    DELEGATED = "delegated"


@dataclass
class Task:
    id: str
    goal: str
    target_mcp: str  # unity, unreal, blender, houdini, cross
    pipeline: str | None = None
    bridge: str | None = None
    depends_on: list[str] = field(default_factory=list)
    status: TaskStatus = TaskStatus.PENDING
    result: dict | None = None
    sub_agent: str | None = None


@dataclass
class OrchestrationPlan:
    id: str
    goal: str
    phases: list[OrchestratorPhase] = field(default_factory=list)
    tasks: list[Task] = field(default_factory=list)
    current_phase: OrchestratorPhase = OrchestratorPhase.PERCEPTION
    tool_plan: list[dict] = field(default_factory=list)


class CognitiveOrchestrator:
    """Orquestador central que implementa el ciclo Cognitive OS.
    Usa GraphEngine para consulta y navegacion del grafo de conocimiento."""

    def __init__(self, graph_path: str = "lab/graph/graph_master.json"):
        from graph.graph_engine import GraphEngine

        self.engine = GraphEngine(graph_path)
        self.graph = self.engine.graph_data
        self.active_plan: OrchestrationPlan | None = None
        self.memory: dict[str, Any] = {}
        self.agents: dict[str, Any] = {}
        self.bridges: dict[str, Any] = {}
        self.pipelines: dict[str, Any] = {}

    def register_agent(self, name: str, agent: Any):
        self.agents[name] = agent
        logger.info(f"Agent registered: {name}")

    def register_bridge(self, name: str, bridge: Any):
        self.bridges[name] = bridge
        logger.info(f"Bridge registered: {name}")

    def register_pipeline(self, name: str, pipeline: Any):
        self.pipelines[name] = pipeline
        logger.info(f"Pipeline registered: {name}")

    def perceive(self, goal: str) -> OrchestrationPlan:
        """Fase 1: Perception - usa GraphEngine para entender el contexto."""
        logger.info(f"Perception phase: analyzing goal '{goal}'")

        stats = self.engine.get_stats()
        import uuid

        plan = OrchestrationPlan(
            id=f"plan-{uuid.uuid4().hex[:8]}",
            goal=goal,
            phases=[
                OrchestratorPhase.PERCEPTION,
                OrchestratorPhase.REASONING,
                OrchestratorPhase.PLANNING,
                OrchestratorPhase.ACTION,
                OrchestratorPhase.MEMORY,
                OrchestratorPhase.REFLECTION,
            ],
        )
        logger.info(
            f"Graph loaded: {stats['mcps']} MCPs, {stats['tools']} tools, "
            f"{stats['bridges']} bridges, {stats['pipelines']} pipelines"
        )
        return plan

    def reason(self, plan: OrchestrationPlan) -> OrchestrationPlan:
        """Fase 2: Reasoning - usa GraphEngine pathfinding para plan optimo."""
        logger.info(f"Reasoning phase: optimizing plan {plan.id}")

        pipeline_path = self.engine.find_path_to_pipeline(plan.goal)
        if pipeline_path:
            logger.info(f"Found pipeline path: {len(pipeline_path)} steps")
            for step in pipeline_path:
                target = step["to"]
                if "bridge" in target:
                    task = Task(
                        id=f"task-{len(plan.tasks) + 1}",
                        goal=f"Execute via {step['from_label']} -> {step['to_label']}",
                        target_mcp=target.split("-")[0] if "-" in target else "cross",
                        bridge=target,
                    )
                    plan.tasks.append(task)

        if not plan.tasks:
            pipeline_map = {
                "asset": "pipeline-asset",
                "animation": "pipeline-animation",
                "vfx": "pipeline-vfx",
                "material": "pipeline-material",
                "procedural": "pipeline-procedural",
                "terrain": "pipeline-terrain",
            }
            goal = plan.goal.lower()
            for keyword, pipeline_id in pipeline_map.items():
                if keyword in goal:
                    for edge in self.graph.get("edges", []):
                        if edge["from"] == pipeline_id and "bridge" in edge["to"]:
                            plan.tasks.append(
                                Task(
                                    id=f"task-{len(plan.tasks) + 1}",
                                    goal=f"Execute {edge['to']} via {pipeline_id}",
                                    target_mcp=edge["to"].split("-")[0]
                                    if "-" in edge["to"]
                                    else "cross",
                                    pipeline=pipeline_id,
                                    bridge=edge["to"],
                                )
                            )
        return plan

    def plan(self, plan: OrchestrationPlan) -> OrchestrationPlan:
        """Fase 3: Planning - secuenciar las tareas optimamente."""
        logger.info(f"Planning phase: sequencing {len(plan.tasks)} tasks")

        # Order tasks by dependencies (topological sort with cycle detection)
        ordered: list[Task] = []
        scheduled: set[str] = set()
        visited: set[str] = set()
        max_iterations = len(plan.tasks) * 2  # safety valve

        iterations = 0
        while len(ordered) < len(plan.tasks) and iterations < max_iterations:
            iterations += 1
            progress = False
            for task in plan.tasks:
                if task.id in scheduled:
                    continue
                deps_met = all(d in scheduled for d in task.depends_on)
                if deps_met:
                    ordered.append(task)
                    scheduled.add(task.id)
                    progress = True
            if not progress:
                # Circular dependency or unresolvable: add remaining tasks
                for task in plan.tasks:
                    if task.id not in scheduled:
                        logger.warning(f"Circular dependency detected for {task.id}, adding anyway")
                        ordered.append(task)
                        scheduled.add(task.id)
                break

        plan.tasks = ordered
        # Tras el topo-sort: adjuntar plan de tools via GraphEngine pathfinding
        # (no altera el orden ya calculado; p.ej. keyword 'city' -> pipeline-asset)
        plan.tool_plan = self.engine.plan_tools(plan.goal)
        logger.info(f"Tool plan attached: {len(plan.tool_plan)} tools via GraphEngine pathfinding")
        return plan

    async def execute(self, plan: OrchestrationPlan) -> dict[str, Any]:
        """Fase 4: Action - ejecutar las tareas."""
        logger.info(f"Action phase: executing {len(plan.tasks)} tasks")
        results = {}

        for task in plan.tasks:
            logger.info(f"Executing {task.id}: {task.goal}")
            if task.bridge and task.bridge in self.bridges:
                bridge = self.bridges[task.bridge]
                try:
                    result = await bridge.send_command(task.goal, {"target": task.target_mcp})
                    task.status = TaskStatus.COMPLETED
                    task.result = result
                    results[task.id] = result
                except Exception as e:
                    task.status = TaskStatus.FAILED
                    task.result = {"error": str(e)}
                    results[task.id] = {"error": str(e)}
            else:
                task.status = TaskStatus.FAILED
                results[task.id] = {"error": f"Bridge {task.bridge} not found"}

        return results

    def remember(self, plan: OrchestrationPlan, results: dict):
        """Fase 5: Memory - almacenar resultados para futuras consultas."""
        logger.info(f"Memory phase: storing {len(results)} results")
        self.memory[plan.id] = {
            "goal": plan.goal,
            "tasks": len(plan.tasks),
            "results": results,
            "success": all(t.status == TaskStatus.COMPLETED for t in plan.tasks),
        }

    def get_graph_stats(self) -> dict:
        """Retorna estadisticas del grafo desde GraphEngine."""
        return self.engine.get_stats()

    def reflect(self, plan: OrchestrationPlan, results: dict) -> str:
        """Fase 6: Reflection - analizar resultados y proponer mejoras."""
        logger.info("Reflection phase: analyzing execution")
        successes = sum(1 for t in plan.tasks if t.status == TaskStatus.COMPLETED)
        failures = sum(1 for t in plan.tasks if t.status == TaskStatus.FAILED)
        total = len(plan.tasks)

        report = f"Executed {total} tasks: {successes} succeeded, {failures} failed"
        if failures > 0:
            report += "\nFailed tasks:"
            for t in plan.tasks:
                if t.status == TaskStatus.FAILED:
                    report += f"\n  - {t.id}: {t.goal} -> {t.result}"
        if total > 0:
            report += f"\nOverall success rate: {successes / total * 100:.0f}%"
        else:
            report += "\nOverall success rate: N/A (no tasks)"
        return report

    async def run(self, goal: str) -> dict[str, Any]:
        """Ciclo completo Cognitive OS: Perceive -> Reason -> Plan -> Act -> Remember -> Reflect."""
        plan = self.perceive(goal)
        plan = self.reason(plan)
        plan = self.plan(plan)
        results = await self.execute(plan)
        self.remember(plan, results)
        report = self.reflect(plan, results)
        return {
            "plan_id": plan.id,
            "goal": goal,
            "tasks_executed": len(plan.tasks),
            "results": results,
            "reflection": report,
        }


# Singleton
_orchestrator: CognitiveOrchestrator | None = None


def get_orchestrator() -> CognitiveOrchestrator:
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = CognitiveOrchestrator()
    return _orchestrator
