---
name: search-game-knowledge
description: Use when something in a 3D game or scene looks, sounds or runs wrong and the cause is not clear, when choosing between techniques, tools, asset sources or AI models for a game, or before a long search on the web about light, materials, water, plants, cities, characters, audio, performance, licences or agents. Also in Spanish - buscar por qué algo se ve mal en un juego 3D y cómo arreglarlo.
---

# Search what the kit knows

A graph of techniques, tools, symptoms, risks, licences and limits, each one with its evidence. It works without
network and needs only Python 3.11 or later. `$SKILL` is the folder of this file.

```bash
python3 $SKILL/scripts/knowledge.py search "looks plastic"
python3 $SKILL/scripts/knowledge.py search "parece de plástico" --type technique -n 3
python3 $SKILL/scripts/knowledge.py show symptom:looks-plastic
```

1. **Search for what you see,** in two or three words, not for what you think is the cause. Try other words once. English
   finds more than Spanish.
2. Read the relations. `fixes` and `causes` come first.
3. **Read the evidence before you use a number:** `measured` (our own number), `read` (seen in the source), `computed` (from a formula, not seen in a game), `reported` (its
   author says so), `idea` (nobody here has tried it). Tell the person which one it is.
4. Open the guide of the result. The graph says what exists; the guide says in which order to do it.
5. Nothing useful, or `WEAK`: say so, and search outside. Do not stretch a result that does not fit.

A licence in the graph has a date. Open the current one before you ship.

## Add knowledge

One JSON file for each topic in `topics/`, next to its guide. Then:

```bash
python3 $SKILL/scripts/knowledge.py check
python3 $SKILL/scripts/knowledge.py page docs/knowledge.md
```

Kinds: technique, tool, asset, workflow, principle, risk, license, symptom, metric, engine, skill. Relations: fixes,
causes, requires, conflicts_with, measured_by, improves, alternative_to, precedes, part_of, implements, works_in,
licensed_under, costs.
