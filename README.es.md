# GameDev Agent Kit, en español

Skills, listas de herramientas comprobadas y proyectos de inicio para usar agentes de IA con Unity,
Unreal Engine, Blender, Houdini, Godot, DaVinci Resolve e img2threejs. La documentación completa está
en [inglés](README.md).

**El problema:** un agente que trabaja con un motor de juegos llama a menudo a herramientas que no existen.
Este repositorio lee los nombres reales del código de ocho proyectos abiertos y falla en sus propias
pruebas si un documento nombra una que no está.

## Modelar un lugar real en Blender

```bash
claude plugin marketplace add rotprods/gamedev-agent-kit
```

```bash
claude plugin install real-place-modeler@gamedev-agent-kit
```

Después pídelo en español: «Modela el Templo de Debod 1:1 en Blender, por dentro y por fuera», y pega tus
fotos. El agente te contesta en tu idioma. [Cómo funciona](docs/real-places.md).

## Usar las skills

```bash
git clone https://github.com/rotprods/gamedev-agent-kit.git
mkdir -p mi-juego/.claude/skills
cp -r gamedev-agent-kit/.claude/skills/blender-mcp mi-juego/.claude/skills/
```

## Aprendizajes

Hay <!-- auto:lesson-count -->56<!-- /auto:lesson-count --> lecciones de trabajo real, cada una con su prueba:
[qué falló y cómo evitarlo](learnings/README.md), en inglés.

Las [guías](docs/guides/README.md) explican cómo hacer cada tipo de trabajo, y
[este grafo](docs/asset-graph.md) ayuda a encontrar assets gratis con su licencia. También en inglés.

[Conectar tu primer programa](docs/getting-started.md) · [Seguridad](SECURITY.md) ·
[Colaborar](CONTRIBUTING.md) · Licencia MIT
