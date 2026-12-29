"""
Connector: img2threejs -> Blender

Puente entre el pipeline de reconstruccion 3D de img2threejs y
el modelado/refinamiento en Blender.

Pipeline:
  Reference Image -> img2threejs (forge) -> TS Code -> glTF -> Blender -> FBX -> Engine
"""

import json
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger("connector-img2threejs-blender")


class Img2ThreeJSBlenderConnector:
    """Conecta el pipeline de img2threejs con Blender MCP."""

    def __init__(self):
        self.active_jobs: Dict[str, dict] = {}

    def forge_to_blender(self, forge_result: dict, options: Optional[dict] = None) -> dict:
        """
        Convierte el resultado del forge pipeline de img2threejs
        en comandos para Blender MCP.

        forge_result: Salida de stage3_build del forge pipeline
        options: Opciones de conversion (refinar, texturizar, etc.)
        """
        options = options or {}
        commands = []

        # Extraer informacion del modelo del forge result
        model_info = forge_result.get("model", {})
        detail_inventory = forge_result.get("detail_inventory", {})
        materials = model_info.get("materials", [])

        # blender-mcp has no tools for objects, modifiers or materials: everything
        # goes through execute_blender_code. repr() keeps spec text from becoming code.
        def run(*lines: str) -> None:
            code = "\n".join(("import bpy", *lines))
            commands.append({"tool": "execute_blender_code", "params": {"code": code}})

        name = str(model_info.get("name", "reconstructed_model"))
        obj = f"obj = bpy.data.objects[{name!r}]"

        run(
            f"mesh = bpy.data.meshes.new({name!r})",
            f"obj = bpy.data.objects.new({name!r}, mesh)",
            "bpy.context.collection.objects.link(obj)",
        )

        for detail in detail_inventory.get("details", []):
            detail_type = detail.get("type", "")
            if detail_type == "bevel":
                run(
                    obj,
                    "mod = obj.modifiers.new('Bevel', 'BEVEL')",
                    f"mod.width = {float(detail.get('width', 0.01))}",
                    f"mod.segments = {int(detail.get('segments', 2))}",
                )
            elif detail_type == "subdivision":
                run(
                    obj,
                    "mod = obj.modifiers.new('Subdivision', 'SUBSURF')",
                    f"mod.levels = {int(detail.get('levels', 2))}",
                )

        for mat in materials:
            color = [float(c) for c in mat.get("base_color", [0.8, 0.8, 0.8])[:3]] + [1.0]
            run(
                obj,
                f"mat = bpy.data.materials.new({str(mat.get('name', 'material'))!r})",
                "mat.use_nodes = True",
                "bsdf = mat.node_tree.nodes['Principled BSDF']",
                f"bsdf.inputs['Base Color'].default_value = {color}",
                f"bsdf.inputs['Roughness'].default_value = {float(mat.get('roughness', 0.5))}",
                f"bsdf.inputs['Metallic'].default_value = {float(mat.get('metallic', 0.0))}",
                "obj.data.materials.append(mat)",
            )

        if options.get("render_preview", False):
            commands.append({"tool": "look", "params": {"mode": "angles"}})

        job_id = f"forge2blender-{len(self.active_jobs)}"
        self.active_jobs[job_id] = {
            "status": "planned",
            "commands": commands,
            "forge_source": model_info.get("name", "unknown"),
        }

        return {
            "job_id": job_id,
            "status": "planned",
            "commands_count": len(commands),
            "commands": commands,
        }

    def get_job_status(self, job_id: str) -> Optional[dict]:
        return self.active_jobs.get(job_id)

    def get_detail_inventory_summary(self, forge_result: dict) -> dict:
        """Resume el detail inventory para guiar el refinamiento en Blender."""
        inventory = forge_result.get("detail_inventory", {})
        return {
            "total_details": len(inventory.get("details", [])),
            "detail_types": list(
                set(d.get("type", "unknown") for d in inventory.get("details", []))
            ),
            "has_pbr_evidence": "pbr_evidence" in forge_result,
            "has_landmarks": "landmarks" in forge_result,
            "subject_type": forge_result.get("subject_type", "unknown"),
            "recommended_blender_workflow": self._recommend_workflow(inventory),
        }

    def _recommend_workflow(self, inventory: dict) -> str:
        details = inventory.get("details", [])
        types = set(d.get("type") for d in details)
        if "bevel" in types and "subdivision" in types:
            return "hard_surface_refinement"
        if "landmark" in types:
            return "character_anatomy_refinement"
        return "general_refinement"
