"""Unreal and Blender: stub. Every command reports what to do instead."""

from typing import Optional

NOT_IMPLEMENTED = {
    "convert_static_mesh": "Export .fbx from Blender and import it by hand in Unreal.",
    "convert_skeletal_mesh": "Export .fbx with its armature and import it by hand in Unreal.",
    "convert_animation": "Export .fbx with its actions and import it by hand in Unreal.",
    "fbx_export": "Use execute_blender_code with bpy.ops.export_scene.fbx.",
}


class UnrealBlenderConnector:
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
        if command in NOT_IMPLEMENTED:
            return {
                "success": False,
                "error": f"{command} is not implemented. {NOT_IMPLEMENTED[command]}",
            }
        return {"success": False, "error": f"Unknown command: {command}"}
