# Planner

**Status: experimental.** `orchestrator.py` turns a sentence into a list of tasks. It looks for key words,
puts the tasks in order and suggests tools from `lab/graph/graph_master.json`. It does not call a language model
or an MCP server: `execute` hands each task to a connector from `lab/bridges/`, and most of those are stubs.
