"""
Serializer v2.0 — Serializacion y conversion de datos entre MCPs.

Maneja la conversion de formatos de assets entre los diferentes
motores graficos: FBX, glTF, USD, materiales, animaciones, etc.
"""

import json
import logging
import os
import subprocess
import tempfile
from typing import Tuple

from .bridge_protocol import FormatType, MCPId

logger = logging.getLogger("serializer")


class ConversionError(Exception):
    pass


def convert_format(
    data: bytes,
    source_format: FormatType,
    target_format: FormatType,
    source_mcp: MCPId,
    target_mcp: MCPId,
) -> Tuple[bytes, FormatType]:
    """Convierte datos entre formatos de asset."""
    if source_format == target_format:
        return data, source_format

    conversion_map = {
        (FormatType.FBX, FormatType.GLTF): _fbx_to_gltf,
        (FormatType.GLTF, FormatType.FBX): _gltf_to_fbx,
        (FormatType.OBJ, FormatType.FBX): _obj_to_fbx,
        (FormatType.FBX, FormatType.USD): _fbx_to_usd,
        (FormatType.USD, FormatType.FBX): _usd_to_fbx,
        (FormatType.GLTF, FormatType.GLB): _gltf_to_glb,
        (FormatType.TS_SOURCE, FormatType.GLTF): _ts_to_gltf,
        (FormatType.TS_SOURCE, FormatType.JSON): _ts_to_gltf,
    }

    converter = conversion_map.get((source_format, target_format))
    if converter:
        logger.info(f"Converting {source_format} -> {target_format}")
        return converter(data)

    raise ConversionError(
        f"No converter available: {source_format} -> {target_format} ({source_mcp} -> {target_mcp})"
    )


def _fbx_to_gltf(data: bytes) -> Tuple[bytes, FormatType]:
    """FBX -> glTF usando conversores externos o embebidos."""
    with tempfile.NamedTemporaryFile(suffix=".fbx", delete=False) as fbx:
        fbx.write(data)
        fbx_path = fbx.name

    gltf_path = fbx_path.replace(".fbx", ".gltf")

    try:
        # Intentar conversores externos
        for tool in ["assimp", "fbx2gltf", "blender"]:
            try:
                if tool == "assimp":
                    subprocess.run(
                        ["assimp", "export", fbx_path, gltf_path],
                        check=True,
                        capture_output=True,
                        timeout=60,
                    )
                elif tool == "fbx2gltf":
                    subprocess.run(
                        ["fbx2gltf", fbx_path, gltf_path],
                        check=True,
                        capture_output=True,
                        timeout=60,
                    )
                elif tool == "blender":
                    subprocess.run(
                        [
                            "blender",
                            "--background",
                            "--python-expr",
                            f"import bpy; bpy.ops.import_scene.fbx(filepath='{fbx_path}'); "
                            f"bpy.ops.export_scene.gltf(filepath='{gltf_path}')",
                        ],
                        check=True,
                        capture_output=True,
                        timeout=300,
                    )
                break
            except (subprocess.CalledProcessError, FileNotFoundError):
                continue
        else:
            # Fallback: conversion via script
            return _convert_geometry_placeholder(data, FormatType.FBX, FormatType.GLTF)

        with open(gltf_path, "rb") as f:
            result = f.read()
        return result, FormatType.GLTF
    finally:
        for p in [fbx_path, gltf_path]:
            try:
                os.unlink(p)
            except OSError:
                pass


def _gltf_to_fbx(data: bytes) -> Tuple[bytes, FormatType]:
    """glTF -> FBX."""
    return _convert_geometry_placeholder(data, FormatType.GLTF, FormatType.FBX)


def _obj_to_fbx(data: bytes) -> Tuple[bytes, FormatType]:
    """OBJ -> FBX."""
    return _convert_geometry_placeholder(data, FormatType.OBJ, FormatType.FBX)


def _fbx_to_usd(data: bytes) -> Tuple[bytes, FormatType]:
    """FBX -> USD."""
    return _convert_geometry_placeholder(data, FormatType.FBX, FormatType.USD)


def _usd_to_fbx(data: bytes) -> Tuple[bytes, FormatType]:
    """USD -> FBX."""
    return _convert_geometry_placeholder(data, FormatType.USD, FormatType.FBX)


def _gltf_to_glb(data: bytes) -> Tuple[bytes, FormatType]:
    """glTF -> glTF Binary (GLB)."""
    return _convert_geometry_placeholder(data, FormatType.GLTF, FormatType.GLB)


def _ts_to_gltf(data: bytes) -> Tuple[bytes, FormatType]:
    """TypeScript THREE.Group -> glTF via evaluacion."""
    logger.info("Converting TypeScript THREE.Group code to glTF format descriptor")
    ts_code = data.decode("utf-8")
    descriptor = {
        "format": "gltf",
        "source": "img2threejs",
        "type": "Three.js Group",
        "generated_from": "code",
        "code_length": len(ts_code),
        "code_preview": ts_code[:500],
        "metadata": {
            "generator": "img2threejs v1.5.0",
            "exportable_formats": ["gltf", "glb", "fbx"],
        },
    }
    return json.dumps(descriptor, indent=2).encode(), FormatType.JSON


def _convert_geometry_placeholder(
    data: bytes, src: FormatType, dst: FormatType
) -> Tuple[bytes, FormatType]:
    """Placeholder para conversion que requiere herramientas externas."""
    descriptor = {
        "source_format": src.value,
        "target_format": dst.value,
        "data_size": len(data),
        "data_preview": data[:200].hex(),
        "note": f"Conversion {src} -> {dst} requires external tool installed on host",
        "recommended_tools": {
            (FormatType.FBX, FormatType.GLTF): "fbx2gltf, assimp, Blender",
            (FormatType.GLTF, FormatType.FBX): "Blender",
            (FormatType.OBJ, FormatType.FBX): "Blender, assimp",
            (FormatType.FBX, FormatType.USD): "USD SDK, Blender",
            (FormatType.USD, FormatType.FBX): "USD SDK, Blender",
        }.get((src, dst), "Blender"),
    }
    return json.dumps(descriptor, indent=2).encode(), FormatType.JSON


def extract_material_parameters(data: dict, source_mcp: MCPId) -> dict:
    """Extrae parametros de material de un MCP y los normaliza."""
    if source_mcp == MCPId.BLENDER:
        return {
            "type": "principled_bsdf",
            "base_color": data.get("base_color", [1, 1, 1]),
            "roughness": data.get("roughness", 0.5),
            "metallic": data.get("metallic", 0.0),
            "normal": data.get("normal", None),
            "emission": data.get("emission", None),
        }
    elif source_mcp in (MCPId.UNITY_COPLAYDEV, MCPId.UNITY_IVANMURZAK):
        return {
            "type": "unity_lit",
            "base_color": data.get("base_color", [1, 1, 1]),
            "smoothness": data.get("smoothness", 0.5),
            "metallic": data.get("metallic", 0.0),
            "normal": data.get("normal", None),
            "emission": data.get("emission", None),
        }
    elif source_mcp == MCPId.UNREAL:
        return {
            "type": "unreal_pbr",
            "base_color": data.get("base_color", [1, 1, 1]),
            "roughness": data.get("roughness", 0.5),
            "metallic": data.get("metallic", 0.0),
            "normal": data.get("normal", None),
            "emission": data.get("emission", None),
        }
    return data


def convert_material(material: dict, source_mcp: MCPId, target_mcp: MCPId) -> dict:
    """Convierte parametros de material entre MCPs."""
    normalized = extract_material_parameters(material, source_mcp)

    if target_mcp == MCPId.BLENDER:
        smoothness = normalized.get("smoothness")
        roughness = normalized.get("roughness", 0.5)
        if smoothness is not None:
            roughness = 1.0 - smoothness
        return {
            "base_color": normalized.get("base_color", [1, 1, 1]),
            "roughness": roughness,
            "metallic": normalized.get("metallic", 0.0),
            "normal": normalized.get("normal"),
            "emission": normalized.get("emission"),
        }
    elif target_mcp in (MCPId.UNITY_COPLAYDEV, MCPId.UNITY_IVANMURZAK):
        return {
            "base_color": normalized.get("base_color", [1, 1, 1]),
            "smoothness": 1.0 - normalized.get("roughness", 0.5),
            "metallic": normalized.get("metallic", 0.0),
            "normal": normalized.get("normal"),
            "emission": normalized.get("emission"),
        }
    elif target_mcp == MCPId.UNREAL:
        return {
            "base_color": normalized.get("base_color", [1, 1, 1]),
            "roughness": normalized.get("roughness", 0.5),
            "metallic": normalized.get("metallic", 0.0),
            "normal": normalized.get("normal"),
            "emission": normalized.get("emission"),
        }
    return material
