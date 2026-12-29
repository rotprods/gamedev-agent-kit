"""
Connector: DaVinci Resolve MCP <-> Unity MCP

Puente entre la post-produccion de video en Resolve y la captura
de renders desde Unity para produccion de trailers y compositing.

Pipeline:
  Unity (render/play) -> PNG sequence -> Resolve (timeline/grade) -> Deliver
"""

import json
import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger("connector-davinci-unity")


class DavinciResolveUnityConnector:
    """Conecta DaVinci Resolve MCP con Unity MCP para produccion de video."""

    def __init__(self):
        self.projects: Dict[str, dict] = {}

    def unity_capture_to_resolve(
        self,
        unity_frames: List[str],
        project_name: str = "unity_capture",
        options: Optional[dict] = None,
    ) -> dict:
        """
        Prepara frames capturados desde Unity para importarlos en Resolve.

        unity_frames: Lista de rutas a frames PNG desde Unity
        project_name: Nombre del proyecto en Resolve
        options: Opciones de importacion (fps, resolution, etc.)
        """
        options = options or {}
        fps = options.get("fps", 30)
        resolution = options.get("resolution", "1920x1080")

        project_id = f"resolve-{project_name}-{len(self.projects)}"

        resolve_commands = [
            {
                "tool": "resolve_control",
                "action": "open_page",
                "params": {"page": "edit"},
            },
            {
                "tool": "project_manager",
                "action": "create",
                "params": {"name": project_name},
            },
            {
                "tool": "media_pool",
                "action": "safe_import_media",
                "params": {
                    "paths": unity_frames,
                },
            },
        ]

        # Si hay mas de 1 frame, armar timeline
        if len(unity_frames) > 1:
            resolve_commands.append(
                {
                    "tool": "media_pool",
                    "action": "create_timeline_from_clips",
                    "params": {
                        "name": f"{project_name}_timeline",
                        # filled in from the ids that safe_import_media returns
                        "clip_ids": [],
                    },
                }
            )

        self.projects[project_id] = {
            "status": "prepared",
            "project_name": project_name,
            "frames_count": len(unity_frames),
            "fps": fps,
            "resolution": resolution,
            "resolve_commands": resolve_commands,
        }

        return {
            "project_id": project_id,
            "status": "prepared",
            "commands_count": len(resolve_commands),
            "resolve_commands": resolve_commands,
        }

    def resolve_render_to_unity(
        self,
        render_result: dict,
        options: Optional[dict] = None,
    ) -> dict:
        """
        Prepara un render de Resolve para ser usado como textura/video en Unity.

        render_result: Resultado de un render job de Resolve
        options: Opciones de importacion en Unity
        """
        options = options or {}
        output_path = render_result.get("output_path", "")

        unity_commands = [
            {
                "tool": "manage_asset",
                "action": "import",
                "params": {
                    "path": output_path,
                },
            },
        ]

        if options.get("create_material", False):
            unity_commands.append(
                {
                    "tool": "manage_material",
                    "action": "create",
                    "params": {
                        "name": options.get("material_name", "video_material"),
                        "shader": "Video",
                        "texture": output_path,
                    },
                }
            )

        return {
            "status": "prepared",
            "commands_count": len(unity_commands),
            "unity_commands": unity_commands,
        }

    def get_project_status(self, project_id: str) -> Optional[dict]:
        return self.projects.get(project_id)

    def build_trailer_pipeline(self, config: dict) -> dict:
        """
        Construye un pipeline completo de trailer:
        Unity capture -> Resolve edit -> grade -> deliver
        """
        return {
            "pipeline": "game_trailer",
            "stages": [
                {
                    "name": "engine_capture",
                    "mcp": "unity-coplaydev",
                    "tool": "manage_camera",
                    "action": "screenshot_multiview",
                    "config": config.get("capture", {}),
                },
                {
                    "name": "media_import",
                    "mcp": "davinci-resolve-mcp",
                    "tool": "media_pool",
                    "action": "safe_import_media",
                    "config": {},
                },
                {
                    "name": "timeline_edit",
                    "mcp": "davinci-resolve-mcp",
                    "tool": "media_pool",
                    "action": "create_timeline_from_clips",
                    "config": config.get("edit", {}),
                },
                {
                    "name": "color_grade",
                    "mcp": "davinci-resolve-mcp",
                    "tool": "timeline_item_color",
                    "action": "safe_set_cdl",
                    "config": config.get("grade", {}),
                },
                {
                    "name": "render_deliver",
                    "mcp": "davinci-resolve-mcp",
                    "tool": "render",
                    "action": "prepare_delivery_job",
                    "config": config.get("deliver", {}),
                },
            ],
            "total_stages": 5,
            "mcps_involved": ["unity-coplaydev", "davinci-resolve-mcp"],
        }
