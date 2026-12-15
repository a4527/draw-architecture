# Visual conventions

Use the [example SVG](example.svg) as a layout reference. The [drawing kit](../scripts/diagram_kit.py) defines reusable shapes, colors, strokes, and markers.

- Use a white canvas, Inter with system sans-serif fallbacks, dark text (`#1F2937`), and muted secondary labels (`#4B5563`). Use lightly tinted rounded rectangles and a short heading when a boundary matters, such as a VPC, subnet, account, tenant, or deployment group. Draw service and resource icons directly inside their boundary with a short label below or beside them. Avoid individual white cards around icons, including repeated instances or tasks.
- Use a thin dashed outline with a short heading for logical membership that crosses placement boundaries, such as an ECS cluster spanning subnets. Keep network and ownership boundaries legible underneath. Where membership and network placement differ, preserve their distinct scopes and leave adjacent nonmembers outside the dashed outline.
- Default to a service name and at most one short qualifier. Show support paths and endpoint groups with a small icon and label, adding detail only when it is necessary to understand the main flow. Keep endpoint lists, listener settings, scaling settings, and similar details in a separate view or accompanying documentation.
- Lay out the primary flow in one direction. Align similar flows in rows or columns. Place shared services near their consumers and use a distinct boundary for a separate account, network, tenant, or deployment unit when that boundary matters. Keep spacing consistent and give labels room at the intended display size.
- Prefer facing ports aligned on the same row or column. For a right-angle route, use the fewest bends that clear labels and nodes. Reserve diagonals for space constraints that prevent a straight or right-angle route. Put a dot at a real junction. Leave a short gap where independent lines cross. The SVG kit provides `dot()` and `route(..., halo=True)` for those cases. A halo is white, so use an equivalent gap treatment on a tinted background where white would show.
- Put only the symbols present in the view in the legend. Use the same formatting in the legend and along the actual routes. Place labels near the connection they describe and use clear, concise text.

| Meaning | Default style |
| --- | --- |
| Synchronous call | Solid dark arrow (`#1F2937`) |
| Asynchronous message or event | Purple dashed arrow (`#7C3AED`, `6 4`) |
| Dead-letter routing | Red dashed arrow (`#DC2626`, `3 2`) |
| Read-only access | Green dotted arrow (`#16A34A`, `2 4`) |
| Approved write | Thicker orange arrow (`#EA580C`) |
| Human approval | Amber circle with a person glyph at the approval point |
| Planned path | Hollow gray diamond or a labeled planned marker |
| Highlighted workflow step | Dark numbered circle with white text |

Use official AWS4 square tiles for AWS resources. The bundled vector assets cover common AWS resources. In SVG, use `aws4_icon(stencil, x, y, size)` when the stencil is in the bundled [asset set](../scripts/aws4_icon_paths.json). For other AWS resources, check the catalog and use a verified official vector asset. Use the relevant provider's official icon for non-AWS services when available. Keep comparable icon sizes across providers. Use a labeled neutral box for software, services, and protocols that need no provider icon. Preserve existing non-AWS artwork during icon refreshes.
