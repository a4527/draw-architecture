# draw-architecture

An Agent Skill for Codex and Claude that supports creating and revising software architecture diagrams in SVG and draw.io. It includes a Python drawing kit, AWS4 icon assets, and a converter that preserves existing SVG artwork when replacing recognized AWS icons.

![Document processing example](references/example.svg)

## Codex

For a fresh installation, clone the repository into your Codex skills directory.

```bash
git clone https://github.com/a4527/draw-architecture.git "${CODEX_HOME:-$HOME/.codex}/skills/draw-architecture"
```

Invoke `$draw-architecture` in Codex. For example, ask it to draw a deployment view from your infrastructure definitions, verify subnet CIDRs and listener and target ports, and export an editable draw.io file.

## Claude Code

For a fresh personal installation, clone the repository into Claude Code's skills directory.

```bash
git clone https://github.com/a4527/draw-architecture.git ~/.claude/skills/draw-architecture
```

Run `/draw-architecture` in Claude Code. For a project-only installation, use `.claude/skills/draw-architecture` inside the project. See the [Claude Code skills documentation](https://code.claude.com/docs/en/skills).

## Claude web or desktop

Create an upload ZIP from a checkout of this repository.

```bash
git archive --format=zip --prefix=draw-architecture/ -o draw-architecture.zip HEAD
```

Upload and enable the ZIP in [Claude Skills](https://claude.ai/customize/skills/yours). Claude needs code execution enabled to run the bundled Python helpers. See the [Claude custom skills documentation](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills).

## Diagram conventions

- Use a single horizontal or vertical connector when it fits. Use right-angle bends when needed and reserve diagonals for tight layouts.
- Use unboxed icons with short labels. Show deployment boundaries and logical groups only where they help explain the system.
- Verify component membership, request paths, subnet CIDRs, and per-hop ports against the available project sources.

See the [skill instructions](SKILL.md) and [visual conventions](references/style.md).

## Convert an existing SVG

The converter uses Python's standard library. For an SVG with supported AWS tiles, it creates selectable AWS4 shapes while preserving the surrounding artwork in locked SVG layers.

```bash
python3 scripts/svg_to_drawio.py references/example.svg example.drawio
```

For bundled icon asset provenance, see [the source metadata](scripts/aws4_icon_paths.json) and [the accompanying license](scripts/aws4_icon_paths.LICENSE). The bundled vectors were normalized from the [draw.io AWS4 stencil library](https://viewer.diagrams.net/stencils/aws4.xml).
