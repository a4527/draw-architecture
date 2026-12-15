---
name: draw-architecture
description: Create or revise software architecture, deployment, runtime, integration, and workflow diagrams for any project as SVG or draw.io. Use for diagrams with direct or right-angle routes, grouped boundaries, and AWS4 icons, or to refresh AWS icons while preserving existing artwork.
---

# Draw architecture diagrams

Use the same visual conventions across AWS, other clouds, hybrid, and on-premises systems. Read the [visual conventions](references/style.md) for layout, typography, line styles, and icon selection. Use the project's own components, labels, and boundaries.

## Choose the view and the source

- For a new view, use the requested scope and the available architecture description, repository, or infrastructure definitions. Separate deployed and planned elements when both matter. If evidence is incomplete, keep uncertain links out or label them explicitly.
- For a revision, use the existing diagram as the source for topology, positions, labels, arrows, numbering, legend, and shading. Consult implementation to change topology when the request calls for it.
- Choose one view for the question at hand, such as system overview, deployment, runtime boundaries, integration, or a highlighted workflow. For a highlighted workflow, reuse the overview layout and focus existing elements along the relevant path.
- For a tracked generated diagram, update the project generator, regenerate the output, and run its synchronization checks.

## Compose the view

Make the primary flow readable at a glance. Default to unboxed service icons with a short label below or beside each icon. Use boxes and tinted areas for real system, deployment, or ownership boundaries. Use a light dashed outline for logical groupings, such as a cluster spanning multiple subnets. Follow actual membership and keep independently managed services outside the outline. Keep descriptions to the one short line needed to interpret the node or link. Put implementation details and settings in accompanying documentation or a focused view. Show supporting services, such as VPC endpoints, as compact nodes on the relevant route.

## Route connections

Prefer a single horizontal or vertical segment. Use right-angle turns when a single segment cannot reach both endpoints cleanly. Use a diagonal only when the layout cannot accommodate either route after reasonable alignment and spacing adjustments. Apply this order to new diagrams and when rerouting existing connectors. Preserve arrow direction and the meaning of intersections.

## Produce the requested format

- **SVG.** Use the bundled [Python drawing kit](scripts/diagram_kit.py) for the shared styles and AWS4 vectors. Import it from its scripts directory, call `reset()` before drawing, then `save(width, height, Path(...))`. Use project-owned assets or the provider's official icons when appropriate. Keep plain labeled boxes for components without a suitable icon.
- **Editable draw.io.** Create native cells for groups, labels, components, and orthogonal connectors, using the same visual conventions. Check AWS4 identifiers in the bundled [service](references/aws4-shapes-services.md) and [resource](references/aws4-shapes-resources.md) catalogs. Use `shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.<stencil>;` for square AWS4 tiles and use the corresponding icon color.
- **Keep SVG artwork in draw.io.** Use the bundled [converter](scripts/svg_to_drawio.py) for kit-generated AWS4 tiles or recognized legacy GovLens tiles. The AWS tiles become selectable draw.io shapes. Other artwork stays in locked SVG layers in the original paint order. The converter expects a zero-origin SVG viewBox matching the numeric width and height. For an arbitrary SVG, inspect its structure before choosing a conversion method.

```bash
python3 /path/to/draw-architecture/scripts/svg_to_drawio.py source.svg result.drawio
```

Use a `.svg` destination to refresh recognized legacy AWS glyphs as standalone vectors. Use `--replace` when the requested output already exists and should be overwritten. For an unfamiliar custom glyph, verify the service and its icon bounds before replacing it. Matching a glyph by a nearby label alone can replace the wrong artwork.

## Verify the result

Audit the diagram against the available IaC, deployment configuration, architecture specification, or source diagram. Check each in-scope service's name, role, deployment scope, and dependencies. When a platform has clusters, services, tasks, and capacity providers, verify and show the relationships needed to understand the view. Check that simplification preserves shared components, request paths, and deployment boundaries. Mark ambiguities or conflicts in the supporting notes rather than inventing details.

For deployment views that show named subnets, verify each subnet's VPC, availability zone, and public or private role from the source. Show its configured CIDR next to its own label, including applicable IP families when known and relevant. Check sibling subnet ranges for unintended overlap and confirm containment within the corresponding VPC CIDR. Keep unverified CIDRs unspecified.

Validate each displayed port against the available configuration or source diagram. Check the protocol and the receiving component per hop. Distinguish the client-facing listener port from the backend target or container port, and distinguish application and health-check ports when both are shown. A routing hop can forward traffic toward a listener without owning that port. Omit or mark ports as unknown when project evidence is missing.

Parse or open the output and inspect a render when possible at the intended reading size. Check route endpoints, intersections, labels, provider icons, and approval or planned markers where used. For icon-only work, verify the original bounds and paint order and confirm that surrounding artwork is preserved. For editable draw.io, verify that the requested components and connectors are native cells.
