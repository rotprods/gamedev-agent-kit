"""
Connector: IvanMurzak Unity-MCP <-> CoplayDev Unity MCP

Puente entre los dos ecosistemas Unity MCP:
- IvanMurzak: Runtime AI, skills system, CLI, profiler, testing
- CoplayDev: Editor tools, VFX, physics, build, animation

Opera como un proxy que unifica ambos servers bajo una interfaz comun.
"""

import json
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger("connector-unity-ivan-coplay")


class UnityIvanCoplayConnector:
    """Unifica los dos Unity MCPs en una interfaz comun."""

    TOOL_MAP = {
        # Scene management
        "scene-create": {
            "ivan": "rql-mutate",
            "query": "editor | call NewScene()",
            "coplay": "manage_scene:create",
        },
        "scene-open": {
            "ivan": "rql-mutate",
            "query": 'editor | call OpenScene("<path>")',
            "coplay": "manage_scene:load",
        },
        "scene-save": {
            "ivan": "rql-mutate",
            "query": "editor | call SaveScenes()",
            "coplay": "manage_scene:save",
        },
        # GameObject
        "gameobject-create": {
            "ivan": "rql-mutate",
            "query": 'editor | call CreateGameObject({name: "<name>"})',
            "coplay": "manage_gameobject:create",
        },
        "gameobject-destroy": {
            "ivan": "rql-mutate",
            "query": 'objects | where name == "<name>" | call Destroy()',
            "coplay": "manage_gameobject:delete",
        },
        "gameobject-modify": {
            "ivan": "rql-mutate",
            "query": 'objects | where name == "<name>" | set <member> = <value>',
            "coplay": "manage_gameobject:modify",
        },
        # Scripting
        "csharp-exec": {"ivan": "csharp-exec", "coplay": "execute_code"},
        "script-create": {"ivan": "script-update-or-create", "coplay": "manage_script:create"},
        "script-read": {"ivan": "script-read", "coplay": "manage_script:read"},
        # Testing
        "tests-run": {"ivan": "tests-run", "coplay": "run_tests"},
        # Editor control
        "editor-play": {
            "ivan": "rql-mutate",
            "query": "editor | set isPlaying = true",
            "coplay": "manage_editor:play",
        },
        "editor-pause": {
            "ivan": "rql-mutate",
            "query": "editor | set isPaused = true",
            "coplay": "manage_editor:pause",
        },
        "editor-stop": {
            "ivan": "rql-mutate",
            "query": "editor | set isPlaying = false",
            "coplay": "manage_editor:stop",
        },
        # Console
        "console-get-logs": {"ivan": "rql-query", "query": "console", "coplay": "read_console"},
        # Screenshot
        "screenshot-camera": {"ivan": "screenshot-camera", "coplay": "manage_camera:screenshot"},
        "screenshot-game-view": {
            "ivan": "screenshot-game-view",
            "coplay": "manage_camera:screenshot_multiview",
        },
        # Profiler
        "profiler-start": {
            "ivan": "rql-mutate",
            "query": "profiler | call Start()",
            "coplay": "manage_profiler:profiler_start",
        },
        "profiler-stop": {
            "ivan": "rql-mutate",
            "query": "profiler | call Stop()",
            "coplay": "manage_profiler:profiler_stop",
        },
        "profiler-capture-frame": {
            "ivan": "rql-query",
            "query": "profiler",
            "coplay": "manage_profiler:get_frame_timing",
        },
    }

    # Tools exclusivos de cada MCP
    IVAN_ONLY = [
        "csharp-exec",
        "rql-query",
        "rql-mutate",
        "rql-schema",
        "screenshot-isolated",
        "assetstore-library",
        "assetstore-add",
    ]

    COPLAYDEV_ONLY = [
        "manage_vfx",
        "manage_physics",
        "manage_build",
        "manage_animation",
        "manage_prefabs",
        "manage_ui",
        "manage_graphics",
        "manage_packages",
        "manage_probuilder",
        "manage_shader",
        "manage_texture",
        "manage_tools",
        "manage_scriptable_object",
        "batch_execute",
        "generate_audio",
        "generate_image",
        "generate_model",
        "import_model",
        "import_model_file",
    ]

    def __init__(self):
        self.active = False

    def get_unified_tool_list(self) -> dict:
        """Retorna la lista unificada de tools de ambos MCPs."""
        return {
            "shared_tools": list(self.TOOL_MAP.keys()),
            "ivan_only": self.IVAN_ONLY,
            "coplay_only": self.COPLAYDEV_ONLY,
            "total_shared": len(self.TOOL_MAP),
            "total_ivan": len(self.IVAN_ONLY) + len(self.TOOL_MAP),
            "total_coplay": len(self.COPLAYDEV_ONLY) + len(self.TOOL_MAP),
            "total_unified": len(self.TOOL_MAP) + len(self.IVAN_ONLY) + len(self.COPLAYDEV_ONLY),
        }

    def route_tool_call(self, tool_name: str, params: dict) -> dict:
        """Enruta un tool call al MCP adecuado."""
        if tool_name in self.TOOL_MAP:
            mapping = self.TOOL_MAP[tool_name]
            return {
                "primary": "ivanmurzak" if tool_name in self.IVAN_ONLY else "coplaydev",
                "ivan_command": mapping.get("ivan", ""),
                "ivan_query": mapping.get("query"),
                "coplay_command": mapping.get("coplay", ""),
                "both_available": True,
                "params": params,
            }
        elif tool_name in self.IVAN_ONLY:
            return {
                "primary": "ivanmurzak",
                "ivan_command": tool_name,
                "coplay_command": None,
                "both_available": False,
                "params": params,
            }
        elif tool_name in self.COPLAYDEV_ONLY:
            return {
                "primary": "coplaydev",
                "ivan_command": None,
                "coplay_command": tool_name,
                "both_available": False,
                "params": params,
            }
        else:
            return {
                "primary": None,
                "error": f"Unknown tool: {tool_name}",
            }

    def get_runtime_ai_pipeline(self, config: dict) -> dict:
        """
        Pipeline de AI Runtime usando IvanMurzak + CoplayDev.
        1. IvanMurzak ejecuta script en runtime
        2. CoplayDev maneja el editor
        3. IvanMurzak captura profiler
        """
        return {
            "pipeline": "runtime_ai",
            "stages": [
                {
                    "name": "code_execution",
                    "mcp": "unity-ivanmurzak",
                    "tool": "csharp-exec",
                    "config": config.get("code", {}),
                },
                {
                    "name": "editor_control",
                    "mcp": "unity-coplaydev",
                    "tool": "manage_editor",
                    "action": "play",
                },
                {
                    "name": "profiler_capture",
                    "mcp": "unity-ivanmurzak",
                    "tool": "rql-query",
                    "query": "profiler",
                },
                {
                    "name": "debug_analysis",
                    "mcp": "unity-ivanmurzak",
                    "tool": "rql-query",
                    "query": "console",
                },
                {
                    "name": "tests_validation",
                    "mcp": "unity-coplaydev",
                    "tool": "run_tests",
                },
            ],
            "total_stages": 5,
            "mcps_involved": ["unity-ivanmurzak", "unity-coplaydev"],
        }
