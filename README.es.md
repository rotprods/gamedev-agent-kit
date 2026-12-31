# GameDev Agent Kit, en español

Skills, listas de herramientas comprobadas y proyectos de inicio para usar agentes de IA con Unity,
Unreal Engine, Blender, Houdini, Godot, DaVinci Resolve e img2threejs. La documentación completa está
en [inglés](README.md).

**El problema:** un agente que trabaja con un motor de juegos llama a menudo a herramientas que no existen.
Este repositorio lee los nombres reales del código de ocho proyectos abiertos y falla en sus propias
pruebas si un documento nombra una que no está.

## Modelar un lugar real en Blender

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit --sparse .claude-plugin plugins
```

```bash
claude plugin install real-place-modeler@gamedev-agent-kit
```

Después pídelo en español: «Modela el Templo de Debod 1:1 en Blender, por dentro y por fuera», y pega tus
fotos. El agente te contesta en tu idioma. [Cómo funciona](docs/real-places.md).

El plugin trae cuatro skills:

| Skill | Para |
|---|---|
| [model-real-place](plugins/real-place-modeler/skills/model-real-place/SKILL.md) | edificios, interiores y ciudades, y roca natural a partir de fotos: cuevas, arcos, pilares y acantilados |
| [model-natural-place](plugins/real-place-modeler/skills/model-natural-place/SKILL.md) | playas, humedales, sierras y cañones, con sus plantas y animales |
| [model-monument](plugins/real-place-modeler/skills/model-monument/SKILL.md) | estatuas, castillos, torres y ruinas, con lo que tienen alrededor |
| [model-real-building](plugins/real-place-modeler/skills/model-real-building/SKILL.md) | edificios grandes en los que se entra, tiendas y centros comerciales, y el acabado de un interior |

La primera se probó con dos lugares reales. Las otras tres y el método de la roca salen de trabajo real, pero nadie ha
hecho todavía un segundo lugar con ellos.

Hay otro plugin, [game-studio](plugins/game-studio/README.md), con siete skills para hacer un juego con agentes: el proyecto entero, el
aspecto, de foto a modelo, calles, plantas, sonido y un corto en primera persona. Salen de leer proyectos de otros y nadie las ha
probado todavía en un trabajo real. Se instala con `claude plugin install game-studio@gamedev-agent-kit`.

## Usar las skills

```bash
git clone https://github.com/rotprods/gamedev-agent-kit.git
mkdir -p mi-juego/.claude/skills
cp -r gamedev-agent-kit/.claude/skills/blender-mcp mi-juego/.claude/skills/
```

## Aprendizajes

Hay <!-- auto:lesson-count -->105<!-- /auto:lesson-count --> lecciones de trabajo real, cada una con su prueba:
[qué falló y cómo evitarlo](learnings/README.md), en inglés.

Las [guías](docs/guides/README.md) explican cómo hacer cada tipo de trabajo, y
[este grafo](docs/asset-graph.md) ayuda a encontrar assets gratis con su licencia. También en inglés.

Tu agente puede buscar en español por lo que se ve mal: hay [otro grafo](docs/knowledge.md) que lleva del síntoma a la causa y al
arreglo. Por ejemplo: `python3 .claude/skills/search-game-knowledge/scripts/knowledge.py search juego lento`.

Este repositorio es de lectura y uso libre (MIT). No se aceptan contribuciones de fuera: si quieres cambiar algo, haz tu
propia copia.

[Conectar tu primer programa](docs/getting-started.md) · [Seguridad](SECURITY.md) ·
[Cómo se trabaja aquí](CONTRIBUTING.md) · Licencia MIT
