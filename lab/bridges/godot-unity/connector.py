"""
Connector: Godot MCP <-> Unity MCP

Puente entre Godot Engine y Unity para patrones de desarrollo
cross-engine, traduccion de escenas, y assets compartidos.
"""

import logging
from typing import Any, Dict, Optional

logger = logging.getLogger("connector-godot-unity")


class GodotUnityConnector:
    """Conecta Godot MCP con Unity MCP para desarrollo cross-engine."""

    # Mapeo de conceptos entre Godot y Unity
    CONCEPT_MAP = {
        "Node": "GameObject",
        "Scene": "Scene",
        ".tscn": ".unity",
        "GDScript": "C#",
        "Signal": "UnityEvent",
        "@onready": "Awake()",
        "_ready()": "Start()",
        "_process(delta)": "Update()",
        "_physics_process(delta)": "FixedUpdate()",
        "Node2D": "GameObject (2D)",
        "Node3D": "GameObject (3D)",
        "Sprite2D": "SpriteRenderer",
        "CollisionShape2D": "Collider2D",
        "RigidBody2D": "Rigidbody2D",
        "Area2D": "Trigger Collider 2D",
        "AnimationPlayer": "Animator",
        "AudioStreamPlayer": "AudioSource",
        "Camera2D": "Camera",
        "CanvasLayer": "Canvas",
        "TileMap": "Tilemap",
        "MeshInstance3D": "MeshRenderer",
        "Material": "Material",
        "ShaderMaterial": "Shader/Material",
        "PackedScene": "Prefab",
        ".tscn (scene file)": ".unity (scene file)",
        ".tres (resource)": ".asset (scriptable object)",
        "export var": "SerializeField / public",
        "@export": "SerializeField",
        "signal": "UnityEvent",
        "emit_signal": "Invoke UnityEvent",
        "get_node": "GameObject.Find / transform.Find",
        "Input.is_action_just_pressed": "Input.GetButtonDown",
        "instantiate": "Instantiate",
        "queue_free": "Destroy",
    }

    TOOL_MAP = {
        "run_project": {"godot": "run_project", "unity": "manage_editor:play"},
        "get_debug_output": {"godot": "get_debug_output", "unity": "read_console"},
        "create_scene": {"godot": "create_scene", "unity": "manage_scene:create"},
        "add_node": {"godot": "add_node", "unity": "manage_gameobject:create"},
        "save_scene": {"godot": "save_scene", "unity": "manage_scene:save"},
        "load_sprite": {"godot": "load_sprite", "unity": "manage_asset:import"},
        "export_mesh_library": {
            "godot": "export_mesh_library",
            "unity": "manage_prefabs:create_from_gameobject",
        },
    }

    def __init__(self):
        self.active = False

    def translate_concept(self, concept: str, target: str = "unity") -> str:
        """Traduce un concepto entre Godot y Unity."""
        if target == "unity":
            return self.CONCEPT_MAP.get(concept, concept)
        else:
            reverse = {v: k for k, v in self.CONCEPT_MAP.items()}
            return reverse.get(concept, concept)

    def get_concept_map(self) -> dict:
        return self.CONCEPT_MAP

    def translate_scene_command(self, godot_command: dict) -> dict:
        """
        Traduce un comando de escena de Godot a Unity.
        """
        tool = godot_command.get("tool", "")
        params = godot_command.get("params", {})

        if tool == "create_scene":
            return {
                "tool": "manage_scene",
                "action": "create",
                "params": {
                    "name": params.get("scenePath", "new_scene")
                    .split("/")[-1]
                    .replace(".tscn", ""),
                },
            }
        elif tool == "add_node":
            return {
                "tool": "manage_gameobject",
                "action": "create",
                "params": {
                    "name": params.get("nodeName", "New GameObject"),
                    "type": self.translate_concept(params.get("nodeType", "Node3D"), "unity"),
                    "parent": params.get("parentNodePath", ""),
                },
            }
        elif tool == "load_sprite":
            return {
                "tool": "manage_asset",
                "action": "import",
                "params": {"path": params.get("texturePath", "")},
            }
        elif tool == "save_scene":
            return {
                "tool": "manage_scene",
                "action": "save",
                "params": {},
            }

        return {"error": f"Unknown tool translation: {tool}"}

    def get_cross_engine_workflow(self, workflow_type: str = "full") -> dict:
        """Retorna un workflow cross-engine completo."""
        workflows = {
            "full": {
                "name": "Cross-Engine Game Development",
                "steps": [
                    {
                        "engine": "blender",
                        "tool": "execute_blender_code",
                        "description": "Modelar, aplicar materiales y exportar",
                    },
                    {"engine": "godot", "tool": "add_node", "description": "Importar a Godot"},
                    {
                        "engine": "unity",
                        "tool": "import_model_file",
                        "description": "Importar a Unity",
                    },
                ],
                "engines": ["blender-mcp", "godot-mcp", "unity-coplaydev"],
            },
            "scene_translation": {
                "name": "Scene Translation Godot -> Unity",
                "steps": [
                    {
                        "engine": "godot",
                        "tool": "create_scene",
                        "description": "Crear escena en Godot",
                    },
                    {"engine": "godot", "tool": "add_node", "description": "Agregar nodos"},
                    {"engine": "godot", "tool": "save_scene", "description": "Guardar escena"},
                    {
                        "engine": "godot",
                        "tool": "export_mesh_library",
                        "description": "Exportar mesh library",
                    },
                    {
                        "engine": "unity",
                        "tool": "import_model_file",
                        "description": "Importar a Unity",
                    },
                    {
                        "engine": "unity",
                        "tool": "manage_scene",
                        "description": "Reconstruir escena",
                    },
                ],
                "engines": ["godot-mcp", "unity-coplaydev"],
            },
            "debug_loop": {
                "name": "Cross-Engine Debug Loop",
                "steps": [
                    {"engine": "godot", "tool": "run_project", "description": "Ejecutar en Godot"},
                    {
                        "engine": "godot",
                        "tool": "get_debug_output",
                        "description": "Capturar debug",
                    },
                    {
                        "engine": "unity",
                        "tool": "manage_editor",
                        "description": "Ejecutar en Unity",
                    },
                    {"engine": "unity", "tool": "read_console", "description": "Capturar console"},
                ],
                "engines": ["godot-mcp", "unity-coplaydev"],
            },
        }

        return workflows.get(workflow_type, workflows["full"])
