# Unreal Engine with agents

> We have not run any of this inside Unreal. The steps come from [a talk by
> Epic](https://www.youtube.com/watch?v=k0tgmrBuIJc) about Unreal 5.8, and the rules from other people's
> projects. Epic calls its connector experimental.

There are two different connectors. This page is about the one that Epic ships with the engine. For the
server in this repository, use the skill `unreal-mcp`. How to limit what any of these servers can do:
[editor servers](editor-servers.md).

## Connect the one from Epic

1. Turn on three plugins: Unreal MCP, All Toolsets and Editor Toolset. Restart the editor.
2. In Editor Preferences, look for Model Context Protocol and let the server start by itself. By hand, in
   the console: `ModelContextProtocol.StartServer`. The port is 8000. Change it if you have several projects
   open.
3. Write the settings of your agent, once for each project: `ModelContextProtocol.GenerateClientConfig
   <Client>`.
4. Open the editor first, and then the agent, from the folder that has `.mcp.json`.
5. Ask what is selected in the editor. It is a question that changes nothing.

If it does not work, read the Output Log, and raise the level of `LogModelContextProtocol`.

The server has no password: [any program on your computer can use
it](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor). Do not open it to
the network, and check that it is not in the game that you publish.

## Ask well

- One task for each prompt, even if you see two faults.
- Use exact names: "the third person character Blueprint", not "the head of the player".
- Ask "what have you understood?", and read the whole plan before you say yes. A yes covers only the files
  that the plan names.
- What appears while you play may not be in the level. Edit the class, not a placed copy.
- Ask for materials made of **nodes**. If not, agents tend to write one block of HLSL.
- Turn on only the sets of tools that the task needs.

## Work safely

- Make a commit before and after each task.
- Only one process writes in each editor.
- Try heavy work on a small copy first, without a window, with a limit of time and of memory.
- Place many objects with PCG or in one call, not one by one.
- A save that failed is a task that failed. A reply of success proves nothing:
  [editors that say success](editors-that-say-success.md).
- If the method that was asked for cannot be used, say so and stop. Do not use another one in silence.
- Before you delete an asset, look at what uses it.

## C++ rules for agents

| Rule | Why |
|---|---|
| Every `UObject*` member has `UPROPERTY()` or is a `TWeakObjectPtr` | the [garbage collector does not see loose pointers](https://dev.epicgames.com/documentation/unreal-engine/unreal-object-handling-in-unreal-engine) |
| Each subscription to an event has its removal | if not, it calls objects that no longer exist |
| Say in which engine file you read a signature | agents make up functions |
| Close the editor to compile when a header changes | Live Coding does not take a new `UFUNCTION` |
| No `Tick` when an event is enough | it costs time in each frame |
| Do not silence warnings to pass a check | it hides the fault |
| `FPSemantics` in precise mode in modules with fixed rules, with their own precompiled header | the usual build uses fast maths |
| No names of engine macros in shared code | [it does not compile](https://github.com/rotprods/gamedev-agent-kit/blob/main/learnings/engines/keep-engine-macro-names-out-of-shared-code.md) |

Code that compiles is not finished. Try the start, the end, a restart, a change of level, and a packaged
game for more than 100 seconds: faults of garbage collection need time to appear.

## A new version of the engine

1. Run the tests that you have on the new version **without changing anything**.
2. Keep the differences in one header.
3. Look at the names of the settings again. They can change without a warning.
4. Do not change version in the middle of a project if you do not need to.
