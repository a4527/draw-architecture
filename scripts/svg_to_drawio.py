#!/usr/bin/env python3
"""Refresh legacy AWS tiles in SVG or convert kit-generated AWS tiles to draw.io shapes."""

import argparse
import base64
import json
import os
import re
import runpy
import sys
import xml.etree.ElementTree as ET
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
from tempfile import NamedTemporaryFile

SVG = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", SVG[1:-1])
FONT = "fontFamily=Helvetica;"
ICONS = {
    "alb": ("application_load_balancer", "#8C4FFF"),
    "apigw": ("api_gateway", "#E7157B"),
    "bedrock": ("bedrock", "#01A88D"),
    "cloudformation": ("cloudformation", "#E7157B"),
    "cloudtrail": ("cloudtrail", "#E7157B"),
    "cloudwatch": ("cloudwatch_2", "#E7157B"),
    "cognito": ("cognito", "#DD344C"),
    "dlq": ("queue", "#E7157B"),
    "dynamodb": ("dynamodb", "#C925D1"),
    "ec2": ("ec2", "#ED7100"),
    "eventbridge": ("eventbridge", "#E7157B"),
    "iam": ("role", "#DD344C"),
    "lambda": ("lambda", "#ED7100"),
    "oidc": ("identity_and_access_management", "#DD344C"),
    "rds": ("rds", "#C925D1"),
    "s3": ("s3", "#3F8624"),
    "s3s": ("s3", "#3F8624"),
    "secrets": ("secrets_manager", "#DD344C"),
    "sqs": ("sqs", "#E7157B"),
}
TRANSLATE_SCALE = re.compile(r"translate\(([^,]+),([^,)]+)\) scale\(([^)]+)\)")
NON_RENDERING = {
    SVG + name for name in ("defs", "mask", "clipPath", "style", "title", "desc")
}


def fingerprint(group):
    return tuple((child.tag, tuple(sorted(child.attrib.items()))) for child in group)


def glyph_key(group):
    return sha256(repr(fingerprint(group)).encode()).hexdigest()


def aws_glyphs(kit_path):
    # diagram_kit stores icon geometry in local coordinates, so size and position
    # are independent of this fingerprint. Load only the specified trusted kit.
    kit = runpy.run_path(str(kit_path))
    fallback = Path(__file__).with_name("legacy_glyphs.json")
    glyphs = {
        key: tuple(value) for key, value in json.loads(fallback.read_text()).items()
    }
    for kind, icon in ICONS.items():
        kit["out"].clear()
        kit["icon"](kind, 0, 0)
        sample = ET.fromstring(
            f'<svg xmlns="{SVG[1:-1]}">' + "".join(kit["out"]) + "</svg>"
        )
        key = glyph_key(sample[1])
        if key in glyphs and glyphs[key] != icon:
            raise ValueError(f"Ambiguous kit glyph: {kind}")
        glyphs[key] = icon
    return glyphs


def catalog(path):
    names = set()
    for kind in ("services", "resources"):
        text = (path / f"aws4-shapes-{kind}.md").read_text(encoding="utf-8")
        names.update(re.findall(r"`([a-z0-9_]+)`", text))
    return names


def default_catalog():
    codex_home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex")
    skill = Path(__file__).resolve().parents[1]
    bundled = skill / "references"
    if (bundled / "aws4-shapes-services.md").is_file():
        return bundled
    for skills in (skill.parent, codex_home / "skills", Path.home() / ".agents/skills"):
        ref = skills / "aws-architecture-diagram/references"
        if (ref / "aws4-shapes-services.md").is_file():
            return ref
    raise ValueError("AWS4 icon catalog missing. Supply --aws4-references.")


def matches(tile, glyph, known, include_aws4=False):
    if tile.tag != SVG + "rect" or glyph.tag != SVG + "g":
        return None
    stencil = glyph.get("data-aws4-stencil")
    if stencil is None:
        icon = known.get(glyph_key(glyph))
    elif (
        include_aws4
        and set(glyph.attrib) == {"transform", "data-aws4-stencil"}
        and set(tile.attrib) == {"x", "y", "width", "height", "fill"}
        and len(glyph) == 1
        and glyph[0].tag == SVG + "path"
        and set(glyph[0].attrib) == {"d", "fill"}
        and glyph[0].get("fill", "").lower() == "#ffffff"
    ):
        icon = (stencil, tile.get("fill"))
    else:
        return None
    transform = TRANSLATE_SCALE.fullmatch(glyph.get("transform", ""))
    if icon is None or transform is None:
        return None
    bounds = {key: tile.get(key) for key in ("x", "y", "width", "height")}
    if None in bounds.values() or tile.get("stroke") or not tile.get("fill"):
        return None
    x, y, scale = map(float, transform.groups())
    if any(
        abs(expected - float(bounds[key])) > 1e-8
        for key, expected in (
            ("x", x),
            ("y", y),
            ("width", scale * 100),
            ("height", scale * 100),
        )
    ):
        return None
    return icon, bounds


def add_shape(parent, id_, style, bounds, connectable):
    cell = ET.SubElement(
        parent,
        "mxCell",
        id=id_,
        style=style + FONT,
        vertex="1",
        parent="1",
        connectable=str(int(connectable)),
        value="",
    )
    ET.SubElement(cell, "mxGeometry", **bounds, **{"as": "geometry"})


def add_svg_layer(parent, source, defs, artwork, index, bounds):
    layer = ET.Element(source.tag, source.attrib)
    layer.extend(deepcopy(item) for item in defs)
    layer.extend(deepcopy(item) for item in artwork)
    data = base64.b64encode(ET.tostring(layer, encoding="utf-8")).decode("ascii")
    style = (
        "shape=image;imageAspect=0;imageBorder=none;imageBackground=none;"
        "movable=0;resizable=0;rotatable=0;editable=0;locked=1;pointerEvents=0;"
        f"image=data:image/svg+xml,{data};"
    )
    add_shape(parent, f"source-art-{index}", style, bounds, False)


def paint_items(elements, glyphs):
    index = 0
    while index < len(elements):
        element = elements[index]
        replacement = (
            matches(element, elements[index + 1], glyphs, include_aws4=True)
            if index + 1 < len(elements)
            else None
        )
        if replacement is not None:
            yield replacement
            index += 2
            continue
        if element.tag == SVG + "g" and set(element.attrib) == {"font-family"}:
            group = ET.Element(element.tag, element.attrib)
            for item in paint_items(list(element), glyphs):
                if isinstance(item, ET.Element):
                    group.append(item)
                else:
                    if len(group):
                        yield group
                    yield item
                    group = ET.Element(element.tag, element.attrib)
            if len(group):
                yield group
        else:
            yield element
        index += 1


def convert(source, glyphs, stencils):
    width, height = source.attrib["width"], source.attrib["height"]
    if source.tag != SVG + "svg" or source.get("viewBox", "").split() != [
        "0",
        "0",
        width,
        height,
    ]:
        raise ValueError(
            "Expected an SVG with a zero-origin viewBox matching width and height."
        )
    canvas = {"x": "0", "y": "0", "width": width, "height": height}
    mxfile = ET.Element("mxfile", host="Electron", compressed="false")
    diagram = ET.SubElement(
        mxfile, "diagram", id="architecture", name="Architecture"
    )
    graph = ET.SubElement(
        diagram,
        "mxGraphModel",
        dx=width,
        dy=height,
        grid="0",
        guides="1",
        connect="1",
        page="0",
        pageWidth=width,
        pageHeight=height,
    )
    root = ET.SubElement(graph, "root")
    ET.SubElement(root, "mxCell", id="0")
    ET.SubElement(root, "mxCell", id="1", parent="0")

    definitions = [element for element in source if element.tag in NON_RENDERING]
    artwork = []
    count = 0
    # Keep native icons at the original z-order so scenario masks and highlights
    # affect the AWS tiles in the same order as the original SVG.
    visible = [element for element in source if element.tag not in NON_RENDERING]
    for item in paint_items(visible, glyphs):
        if isinstance(item, ET.Element):
            artwork.append(item)
            continue
        (stencil, color), bounds = item
        if stencil not in stencils:
            raise ValueError(f"Stencil not in the AWS4 catalog: {stencil}")
        if artwork:
            add_svg_layer(root, source, definitions, artwork, count, canvas)
            artwork = []
        count += 1
        style = (
            f"shape=mxgraph.aws4.resourceIcon;resIcon=mxgraph.aws4.{stencil};"
            f"fillColor={color};strokeColor=#ffffff;aspect=fixed;sketch=0;html=1;"
        )
        add_shape(root, f"aws-{stencil}-{count}", style, bounds, True)
    if not count:
        raise ValueError("No AWS tiles matched the supplied kit.")
    if artwork:
        add_svg_layer(root, source, definitions, artwork, count, canvas)
    ET.indent(mxfile, space="  ")
    return ET.tostring(mxfile, encoding="utf-8", xml_declaration=True), count


def refresh_svg(source, glyphs, stencils, assets):
    def visit(parent):
        count = 0
        children = list(parent)
        for index, tile in enumerate(children):
            glyph = children[index + 1] if index + 1 < len(children) else None
            replacement = matches(tile, glyph, glyphs) if glyph is not None else None
            if replacement is None:
                if tile.tag == SVG + "g" and set(tile.attrib) == {"font-family"}:
                    count += visit(tile)
                continue
            (stencil, _), _ = replacement
            if stencil not in stencils:
                raise ValueError(f"Stencil not in the AWS4 catalog: {stencil}")
            asset = assets[stencil]
            tile.attrib.pop("rx", None)
            tile.set("fill", asset["color"])
            transform = glyph.attrib["transform"]
            glyph.attrib.clear()
            glyph.set("transform", transform)
            glyph.set("data-aws4-stencil", stencil)
            del glyph[:]
            ET.SubElement(glyph, SVG + "path", d=asset["path"], fill="#FFFFFF")
            count += 1
        return count

    count = visit(source)
    if not count:
        raise ValueError("No AWS tiles matched the supplied kit.")
    return ET.tostring(source, encoding="utf-8"), count


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--kit", type=Path, default=Path(__file__).with_name("diagram_kit.py"),
        help="trusted drawing kit for matching legacy glyphs (default: bundled kit)",
    )
    parser.add_argument("--aws4-references", type=Path)
    parser.add_argument("--replace", action="store_true")
    args = parser.parse_args()
    try:
        suffix = args.output.suffix.lower()
        if suffix not in (".drawio", ".svg"):
            raise ValueError("The output path must end in .svg or .drawio.")
        if args.output.exists() and not args.replace:
            raise FileExistsError(f"{args.output} exists. Use --replace to update it.")
        stencils = catalog(args.aws4_references or default_catalog())
        source = ET.parse(args.source).getroot()
        glyphs = aws_glyphs(args.kit)
        if suffix == ".svg":
            asset_path = args.kit.with_name("aws4_icon_paths.json")
            assets = json.loads(asset_path.read_text(encoding="utf-8"))["icons"]
            result, count = refresh_svg(source, glyphs, stencils, assets)
        else:
            result, count = convert(source, glyphs, stencils)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with NamedTemporaryFile(dir=args.output.parent, delete=False) as output:
            temporary = Path(output.name)
            try:
                output.write(result)
                output.close()
                temporary.chmod(0o644)
                if args.replace:
                    temporary.replace(args.output)
                else:
                    args.output.hardlink_to(
                        temporary
                    )  # Publish without overwriting another writer.
            finally:
                temporary.unlink(missing_ok=True)
        print(f"{args.output}: {count} official AWS4 icon tiles")
    except (ValueError, OSError, ET.ParseError, KeyError) as error:
        print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
