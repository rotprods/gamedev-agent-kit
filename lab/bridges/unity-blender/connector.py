"""Unity and Blender: material property mapping.

Works on plain data. It does not connect to Unity or Blender.
"""

from typing import Optional

TEXTURES = {
    "_MainTex": "Base Color",
    "_BaseMap": "Base Color",
    "_BumpMap": "Normal",
    "_MetallicGlossMap": "Metallic",
    "_EmissionMap": "Emission Color",
}
VALUES = {
    "_Color": "Base Color",
    "_BaseColor": "Base Color",
    "_Metallic": "Metallic",
    "_EmissionColor": "Emission Color",
}
SMOOTHNESS = ("_Glossiness", "_Smoothness")

NOT_IMPLEMENTED = {
    "convert_mesh": "Export .fbx from Blender and use import_model_file in Unity.",
    "sync_transform": "Set the transform with manage_gameobject in Unity.",
    "export_fbx": "Use execute_blender_code with bpy.ops.export_scene.fbx.",
    "import_gltf": "Use import_model_file in Unity.",
}


class UnityBlenderConnector:
    """Maps Unity Standard and URP Lit properties to Blender Principled BSDF inputs."""

    def __init__(self):
        self.connected = False

    async def connect(self, config: Optional[dict] = None) -> bool:
        """Marks the connector as ready. No network connection is opened."""
        self.connected = True
        return True

    async def disconnect(self):
        self.connected = False

    async def send_command(self, command: str, payload: dict) -> dict:
        if not self.connected:
            return {"success": False, "error": "Not connected"}
        if command == "convert_material":
            return {"success": True, "data": self.convert_material(payload.get("material", {}))}
        if command in NOT_IMPLEMENTED:
            return {
                "success": False,
                "error": f"{command} is not implemented. {NOT_IMPLEMENTED[command]}",
            }
        return {"success": False, "error": f"Unknown command: {command}"}

    @staticmethod
    def convert_material(material: dict) -> dict:
        """Textures win over plain values. Smoothness becomes roughness."""
        converted = {}
        for mapping in (VALUES, TEXTURES):
            for unity_name, blender_name in mapping.items():
                if unity_name in material:
                    converted[blender_name] = material[unity_name]
        for name in SMOOTHNESS:
            if name in material:
                converted["Roughness"] = round(1.0 - material[name], 6)
        return converted
