"""Houdini and the rest: stub. Every command reports what to do instead."""

from typing import Optional

NOT_IMPLEMENTED = {
    "convert_vex_to_hlsl": "VEX has no automatic HLSL translation: bake the result instead.",
    "export_heightfield": "Write a 16-bit image with execute_houdini_code.",
    "convert_pdg_to_pcg": "PDG graphs do not convert to Unreal PCG: export the geometry instead.",
    "export_usd": "Render a USD ROP with execute_houdini_code.",
}


class HoudiniBridgeConnector:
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
