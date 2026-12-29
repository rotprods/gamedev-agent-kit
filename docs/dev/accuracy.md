# How names are checked

1. `scripts/extract_tools.py` reads the pinned submodules and writes the registry. It looks for the places
   where each project declares its tools, such as `@mcp.tool()`.
2. `scripts/validate_all.py` compares everything else with the registry:

| Checked | Rule |
|---|---|
| Graphs | the tool lists are the same as the registry |
| Connectors | each tool and action is in the source |
| Documents and skills | each name in backticks that looks like a tool is one |
| Skills | frontmatter is valid and the name is the folder |
| Paths and links | they exist |

3. `scripts/ci_local.sh` runs both. It fails if the registry is out of date.

## Limits

- It checks names, not that a tool works or that its parameters are right.
- It does not check code blocks.
- An action passes if the text is in the source file of its tool.
- Words that look like tools and are not go in `NOT_TOOLS`, in the validator.
