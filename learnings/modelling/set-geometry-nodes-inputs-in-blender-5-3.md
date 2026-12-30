---
title: Set the inputs of Geometry Nodes the new way in Blender 5.3
programs: Blender 5.3
evidence: measured
date: 2026-12-30
status: active
---

# Set the inputs of Geometry Nodes the new way in Blender 5.3

## What happened

A script that filled the inputs of a Geometry Nodes modifier stopped working in Blender 5.3. The usual line
`modifier["Socket_2"] = 0.5` gives this error:

```text
TypeError: bpy_struct[key] = val: id properties not supported for this type
```

## Why

The inputs are no longer custom properties of the modifier. We tried both ways in Blender 5.3.1 with an empty
scene: the old one fails and the new one works.

## How to avoid it

```python
names = {s.name: s.identifier for s in group.interface.items_tree if s.in_out == "INPUT"}
getattr(modifier.properties.inputs, names["Wind"]).value = 0.5
```

1. Look for the identifier by the name of the input. Do not write `Socket_2` by hand.
2. If the script must run in older versions, look at `bpy.app.version` and keep both ways.
3. After you change it from a script, [tell Blender](../checking/tell-blender-that-a-property-changed.md).

## How to notice it

A script from a tutorial or from a language model fails at the first input of a modifier.
