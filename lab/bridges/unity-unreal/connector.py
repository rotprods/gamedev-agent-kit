"""Unity and Unreal: a table of equivalent names. The output is a reading aid, not code that compiles."""

from typing import Optional

NAMES = (
    ("GetComponent<", "Cast<"),
    ("transform.position", "GetActorLocation()"),
    ("transform.rotation", "GetActorRotation()"),
    ("Vector3", "FVector"),
    ("void Update()", "void Tick(float DeltaTime)"),
)

NOT_IMPLEMENTED = {
    "translate_physics": "Set it with set_physics_properties in Unreal.",
    "translate_material": "Pick an existing material with get_available_materials in Unreal.",
    "sync_scene": "Recreate the objects with set_actor_transform in Unreal.",
}


class UnityUnrealConnector:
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
        if command == "translate_script":
            code = payload.get("code", "")
            for unity_name, unreal_name in NAMES:
                code = code.replace(unity_name, unreal_name)
            return {"success": True, "data": {"translated_code": code, "compiles": False}}
        if command in NOT_IMPLEMENTED:
            return {
                "success": False,
                "error": f"{command} is not implemented. {NOT_IMPLEMENTED[command]}",
            }
        return {"success": False, "error": f"Unknown command: {command}"}
