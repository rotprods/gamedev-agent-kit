# When something goes wrong

If an agent cannot connect to a program, use the skill `mcp-health` first.

| What you see | Look here |
|---|---|
| Blender worked and stopped answering | another window or add-on is using the same port, 9876 by default. Close one |
| A long command dies halfway | the client has a time limit. Split it, or run Blender without a window |
| Everything is huge or tiny | mixed units. Ask for the size of something that you know, in cm |
| A call says success and nothing changed | [editors that say success](editors-that-say-success.md) |
| The render is black | no light, or the camera is inside an object. Print the position of both |
| It looks like plastic | the same roughness everywhere, no bevels, or one flat light |
| Each fix breaks something else | the task is too big. Go back to the last good version and change one part |
| Good in Blender, bad in the engine | procedural materials, or lights that were not exported |
| `id properties not supported for this type` in Blender 5.3 | [Geometry Nodes inputs have a new place](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/set-geometry-nodes-inputs-in-blender-5-3.md) |
| The model does not look like one of the photos | [the camera may be wrong, not the model](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/real-places/solve-the-camera-of-every-photo.md) |
| A colour that no material fixes | [look at the shape](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/light-and-materials/check-the-shape-when-the-colour-is-wrong.md) |
| The video jumps when it starts again | [send time around a circle](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/animation/send-time-around-a-circle.md) |
| The render ends and the folder is empty | the path has a wrong value in it. Print the full path, and look after the first frame |
| Reflections with waves on a curved panel | a surface made with code. [Change the method](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/modelling/the-right-size-is-not-the-right-look.md) |
| Walls that flicker between frames | adaptive sampling. Turn it off for interiors |
| The computer stops during a bake | not enough memory. [Bake in quarters](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/performance/bake-4k-textures-in-quarters.md) |
| Blender stays at 0 % while it renders | not enough memory. [One view per process](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/performance/render-one-view-per-process-in-8-gb.md) |
| A driver works by hand and not from a script | [Blender does not know that the property changed](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/tell-blender-that-a-property-changed.md) |
| The new render is equal to the old one | [the edit did not get in](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/working-with-agents/do-not-build-after-a-failed-edit.md) |
| A tool hangs without a message | [try it with an empty program](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/checking/try-the-tool-with-an-empty-program.md) |
| The agent is connected to Unreal and does nothing | the set of editor tools is off |
| The agent sees no Unreal tools | it was started before the editor, or not from the folder with `.mcp.json` |

If your case is not here, look in the
[lessons, by program](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/README.md#by-program).
