"""
Bridge Protocol v2.0 — Protocolo de comunicacion entre MCPs.

Define el formato de mensajes, tipos de operacion, y esquemas de
serializacion para el intercambio de datos entre motores graficos.
"""

import json
import uuid
from dataclasses import asdict, dataclass, field
from datetime import UTC, datetime
from enum import Enum
from typing import Any, Optional


class MCPId(str, Enum):
    UNITY_COPLAYDEV = "unity-coplaydev"
    UNITY_IVANMURZAK = "unity-ivanmurzak"
    UNREAL = "unreal-engine-mcp"
    BLENDER = "blender-mcp"
    HOUDINI = "houdini-mcp"
    DAVINCI_RESOLVE = "davinci-resolve-mcp"
    GODOT = "godot-mcp"
    IMG2THREEJS = "img2threejs"


class OperationType(str, Enum):
    # Asset operations
    ASSET_CREATE = "asset:create"
    ASSET_IMPORT = "asset:import"
    ASSET_EXPORT = "asset:export"
    ASSET_CONVERT = "asset:convert"
    ASSET_DELETE = "asset:delete"

    # Scene operations
    SCENE_CREATE = "scene:create"
    SCENE_MODIFY = "scene:modify"
    SCENE_QUERY = "scene:query"
    SCENE_DELETE = "scene:delete"

    # Material operations
    MATERIAL_CREATE = "material:create"
    MATERIAL_CONVERT = "material:convert"
    MATERIAL_APPLY = "material:apply"

    # Animation operations
    ANIMATION_CREATE = "animation:create"
    ANIMATION_EXPORT = "animation:export"
    ANIMATION_CONVERT = "animation:convert"

    # VFX operations
    VFX_SIMULATE = "vfx:simulate"
    VFX_EXPORT = "vfx:export"
    VFX_BAKE = "vfx:bake"

    # Pipeline operations
    PIPELINE_START = "pipeline:start"
    PIPELINE_STATUS = "pipeline:status"
    PIPELINE_CANCEL = "pipeline:cancel"
    PIPELINE_RESULT = "pipeline:result"

    # Code operations
    CODE_EXECUTE = "code:execute"
    CODE_COMPILE = "code:compile"

    # Query operations
    QUERY_TOOLS = "query:tools"
    QUERY_SCENE = "query:scene"
    QUERY_ASSETS = "query:assets"
    QUERY_CAPABILITIES = "query:capabilities"

    # 3D Reconstruction
    RECONSTRUCT_3D = "reconstruct:3d"
    RECONSTRUCT_STATUS = "reconstruct:status"

    # Video Post-Production
    VIDEO_EDIT = "video:edit"
    VIDEO_GRADE = "video:grade"
    VIDEO_RENDER = "video:render"
    VIDEO_ANALYSIS = "video:analysis"

    # Runtime AI
    AI_EXECUTE = "ai:execute"
    AI_QUERY = "ai:query"
    AI_GENERATE_SKILLS = "ai:generate-skills"


class FormatType(str, Enum):
    FBX = "fbx"
    GLTF = "gltf"
    GLB = "glb"
    OBJ = "obj"
    USD = "usd"
    USDZ = "usdz"
    PNG = "png"
    EXR = "exr"
    MP4 = "mp4"
    WAV = "wav"
    MP3 = "mp3"
    TS_SOURCE = "ts_source"
    PYTHON_CODE = "python_code"
    CSHARP_CODE = "csharp_code"
    GDScript = "gdscript"
    JSON = "json"
    BINARY = "binary"


class BridgeError(Exception):
    """Error tipado del bridge (compat tests + runtime)."""

    def __init__(self, code: int, message: str):
        self.code = code
        self.message = message
        super().__init__(f"[{code}] {message}")


@dataclass
class BridgeMessage:
    """Mensaje estandar del bridge protocol."""

    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    source: MCPId | str = ""
    target: MCPId | str = ""
    operation: OperationType | str = ""
    payload: dict = field(default_factory=dict)
    format: Optional[FormatType] = None
    timestamp: str = field(default_factory=lambda: datetime.now(UTC).isoformat())
    correlation_id: Optional[str] = None
    error: Optional[str] = None
    metadata: dict = field(default_factory=dict)

    def to_json(self) -> str:
        d = asdict(self)
        d["source"] = self.source.value if isinstance(self.source, MCPId) else self.source
        d["target"] = self.target.value if isinstance(self.target, MCPId) else self.target
        d["operation"] = (
            self.operation.value if isinstance(self.operation, OperationType) else self.operation
        )
        d["format"] = self.format.value if isinstance(self.format, FormatType) else self.format
        return json.dumps(d, ensure_ascii=False)

    @classmethod
    def from_json(cls, data: str) -> "BridgeMessage":
        d = json.loads(data)
        return cls(
            id=d.get("id", str(uuid.uuid4())),
            source=d.get("source", ""),
            target=d.get("target", ""),
            operation=d.get("operation", ""),
            payload=d.get("payload", {}),
            format=d.get("format"),
            timestamp=d.get("timestamp", datetime.now(UTC).isoformat()),
            correlation_id=d.get("correlation_id"),
            error=d.get("error"),
            metadata=d.get("metadata", {}),
        )

    def is_error(self) -> bool:
        return self.error is not None


# Registry de capacidades por MCP
MCP_CAPABILITIES: dict["MCPId", dict[str, Any]] = {
    MCPId.UNITY_COPLAYDEV: {
        "operations": [
            OperationType.SCENE_CREATE,
            OperationType.SCENE_MODIFY,
            OperationType.SCENE_QUERY,
            OperationType.ASSET_IMPORT,
            OperationType.ASSET_EXPORT,
            OperationType.MATERIAL_CREATE,
            OperationType.MATERIAL_CONVERT,
            OperationType.ANIMATION_CREATE,
            OperationType.ANIMATION_EXPORT,
            OperationType.VFX_SIMULATE,
            OperationType.VFX_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.CODE_COMPILE,
            OperationType.QUERY_TOOLS,
            OperationType.QUERY_SCENE,
        ],
        "formats": [
            FormatType.FBX,
            FormatType.GLTF,
            FormatType.OBJ,
            FormatType.PNG,
            FormatType.JSON,
        ],
        "tools": 48,
        "version": "10.1.0",
    },
    MCPId.UNITY_IVANMURZAK: {
        "operations": [
            OperationType.SCENE_CREATE,
            OperationType.SCENE_MODIFY,
            OperationType.SCENE_QUERY,
            OperationType.ASSET_IMPORT,
            OperationType.ASSET_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.CODE_COMPILE,
            OperationType.AI_EXECUTE,
            OperationType.AI_QUERY,
            OperationType.AI_GENERATE_SKILLS,
            OperationType.QUERY_TOOLS,
            OperationType.QUERY_SCENE,
        ],
        "formats": [FormatType.CSHARP_CODE, FormatType.JSON, FormatType.PNG],
        "tools": 76,
        "runtime_ai": True,
        "version": "0.86.3",
    },
    MCPId.UNREAL: {
        "operations": [
            OperationType.SCENE_CREATE,
            OperationType.SCENE_MODIFY,
            OperationType.SCENE_QUERY,
            OperationType.ASSET_IMPORT,
            OperationType.ASSET_EXPORT,
            OperationType.MATERIAL_CREATE,
            OperationType.MATERIAL_CONVERT,
            OperationType.ANIMATION_CREATE,
            OperationType.ANIMATION_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.CODE_COMPILE,
            OperationType.QUERY_TOOLS,
            OperationType.QUERY_SCENE,
        ],
        "formats": [
            FormatType.FBX,
            FormatType.GLTF,
            FormatType.USD,
            FormatType.OBJ,
            FormatType.JSON,
        ],
        "tools": 43,
        "version": "latest",
    },
    MCPId.BLENDER: {
        "operations": [
            OperationType.ASSET_CREATE,
            OperationType.ASSET_EXPORT,
            OperationType.ASSET_CONVERT,
            OperationType.SCENE_CREATE,
            OperationType.SCENE_MODIFY,
            OperationType.SCENE_QUERY,
            OperationType.MATERIAL_CREATE,
            OperationType.MATERIAL_CONVERT,
            OperationType.MATERIAL_APPLY,
            OperationType.ANIMATION_CREATE,
            OperationType.ANIMATION_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.QUERY_TOOLS,
        ],
        "formats": [
            FormatType.FBX,
            FormatType.GLTF,
            FormatType.GLB,
            FormatType.OBJ,
            FormatType.USD,
            FormatType.PNG,
            FormatType.JSON,
        ],
        "tools": 22,
        "version": "latest",
    },
    MCPId.HOUDINI: {
        "operations": [
            OperationType.VFX_SIMULATE,
            OperationType.VFX_EXPORT,
            OperationType.VFX_BAKE,
            OperationType.ASSET_CREATE,
            OperationType.ASSET_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.QUERY_TOOLS,
            OperationType.QUERY_SCENE,
        ],
        "formats": [
            FormatType.USD,
            FormatType.FBX,
            FormatType.GLTF,
            FormatType.EXR,
            FormatType.PNG,
            FormatType.JSON,
        ],
        "tools": 25,
        "version": "latest",
    },
    MCPId.DAVINCI_RESOLVE: {
        "operations": [
            OperationType.VIDEO_EDIT,
            OperationType.VIDEO_GRADE,
            OperationType.VIDEO_RENDER,
            OperationType.VIDEO_ANALYSIS,
            OperationType.ASSET_IMPORT,
            OperationType.ASSET_EXPORT,
            OperationType.QUERY_TOOLS,
            OperationType.PIPELINE_START,
            OperationType.PIPELINE_STATUS,
        ],
        "formats": [
            FormatType.MP4,
            FormatType.EXR,
            FormatType.PNG,
            FormatType.WAV,
            FormatType.MP3,
            FormatType.JSON,
        ],
        "tools": 34,
        "granular_tools": 390,
        "advanced_tools": 18,
        "version": "2.67.1",
    },
    MCPId.GODOT: {
        "operations": [
            OperationType.SCENE_CREATE,
            OperationType.SCENE_MODIFY,
            OperationType.SCENE_QUERY,
            OperationType.ASSET_IMPORT,
            OperationType.ASSET_EXPORT,
            OperationType.CODE_EXECUTE,
            OperationType.QUERY_TOOLS,
            OperationType.QUERY_SCENE,
        ],
        "formats": [
            FormatType.GLTF,
            FormatType.GLB,
            FormatType.OBJ,
            FormatType.JSON,
            FormatType.GDScript,
        ],
        "tools": 14,
        "version": "0.1.1",
    },
    MCPId.IMG2THREEJS: {
        "operations": [
            OperationType.RECONSTRUCT_3D,
            OperationType.RECONSTRUCT_STATUS,
            OperationType.ASSET_EXPORT,
            OperationType.QUERY_TOOLS,
        ],
        "formats": [FormatType.TS_SOURCE, FormatType.GLTF, FormatType.GLB, FormatType.JSON],
        "tools": 43,
        "forge_stages": 4,
        "version": "1.5.0",
    },
}


def get_route(source: MCPId, target: MCPId, operation: OperationType) -> Optional[str]:
    """Encuentra la ruta optima entre dos MCPs para una operacion."""
    from_caps = MCP_CAPABILITIES.get(source)
    to_caps = MCP_CAPABILITIES.get(target)

    if not from_caps or not to_caps:
        return None

    if operation not in from_caps.get("operations", []):
        return None

    # Buscar bridge directo
    bridge_map = {
        (MCPId.UNITY_COPLAYDEV, MCPId.BLENDER): "lab/bridges/unity-blender",
        (MCPId.UNITY_COPLAYDEV, MCPId.UNREAL): "lab/bridges/unity-unreal",
        (MCPId.UNREAL, MCPId.BLENDER): "lab/bridges/unreal-blender",
        (MCPId.HOUDINI, MCPId.UNITY_COPLAYDEV): "lab/bridges/houdini-bridge",
        (MCPId.HOUDINI, MCPId.UNREAL): "lab/bridges/houdini-bridge",
        (MCPId.HOUDINI, MCPId.BLENDER): "lab/bridges/houdini-bridge",
        (MCPId.IMG2THREEJS, MCPId.BLENDER): "lab/bridges/img2threejs-blender",
        (MCPId.IMG2THREEJS, MCPId.UNITY_COPLAYDEV): "lab/bridges/img2threejs-unity",
        (MCPId.IMG2THREEJS, MCPId.UNREAL): "lab/bridges/img2threejs-unreal",
        (MCPId.IMG2THREEJS, MCPId.GODOT): "lab/bridges/img2threejs-godot",
        (MCPId.DAVINCI_RESOLVE, MCPId.UNITY_COPLAYDEV): "lab/bridges/davinci-resolve-unity",
        (MCPId.DAVINCI_RESOLVE, MCPId.BLENDER): "lab/bridges/davinci-resolve-blender",
        (MCPId.DAVINCI_RESOLVE, MCPId.GODOT): "lab/bridges/davinci-resolve-godot",
        (MCPId.DAVINCI_RESOLVE, MCPId.UNREAL): "lab/bridges/davinci-resolve-unreal",
        (MCPId.DAVINCI_RESOLVE, MCPId.HOUDINI): "lab/bridges/davinci-resolve-houdini",
        (MCPId.UNITY_IVANMURZAK, MCPId.UNITY_COPLAYDEV): "lab/bridges/unity-ivan-coplay",
        (MCPId.UNITY_IVANMURZAK, MCPId.GODOT): "lab/bridges/unity-ivan-godot",
        (MCPId.GODOT, MCPId.UNITY_COPLAYDEV): "lab/bridges/godot-unity",
        (MCPId.GODOT, MCPId.BLENDER): "lab/bridges/godot-blender",
        (MCPId.GODOT, MCPId.UNREAL): "lab/bridges/godot-unreal",
    }

    route = bridge_map.get((source, target))
    if route:
        return route

    # Rutas indirectas via middleware
    return "lab/bridges/middleware"


def get_common_format(source: MCPId, target: MCPId) -> Optional[FormatType]:
    """Encuentra el formato comun entre dos MCPs."""
    from_caps = MCP_CAPABILITIES.get(source)
    to_caps = MCP_CAPABILITIES.get(target)

    if not from_caps or not to_caps:
        return None

    from_formats = set(from_caps.get("formats", []))
    to_formats = set(to_caps.get("formats", []))

    common = from_formats & to_formats

    # Preferencias de formato
    preference = [
        FormatType.GLTF,
        FormatType.FBX,
        FormatType.USD,
        FormatType.JSON,
        FormatType.PNG,
        FormatType.OBJ,
    ]

    for fmt in preference:
        if fmt in common:
            return fmt

    return common.pop() if common else None
