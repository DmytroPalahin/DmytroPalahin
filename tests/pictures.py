"""What the tests of the pictures share: reading an SVG the tools have drawn."""

from xml.etree import ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"
# how much of its width a line has on the left of its `x`, by anchor
BEFORE: dict[str, float] = {"start": 0, "middle": 0.5}


def parsed(svg: str) -> ET.Element:
    # the picture is the one this repository has just drawn
    return ET.fromstring(svg)  # noqa: S314


def title(svg: str) -> str | None:
    """What a screen reader says in place of the picture."""
    return parsed(svg=svg).findtext(f"{SVG}title")


def written(svg: str) -> list[str]:
    """The lines of a picture, in the order it draws them."""
    return ["".join(node.itertext()) for node in parsed(svg=svg).iter(f"{SVG}text")]


def spans(svg: str) -> list[tuple[float, float]]:
    """Where each line begins and ends, from the left of the picture."""
    found: list[tuple[float, float]] = []
    for node in parsed(svg=svg).iter(f"{SVG}text"):
        length: float = float(node.attrib["textLength"])
        left: float = (
            float(node.attrib["x"]) - BEFORE[node.attrib["text-anchor"]] * length
        )
        found.append((left, left + length))
    return found


def boxes(svg: str) -> list[tuple[float, float, float, float]]:
    """The left, the top, the right and the bottom of each box of a picture."""
    found: list[tuple[float, float, float, float]] = []
    for node in parsed(svg=svg).iter(f"{SVG}rect"):
        left: float = float(node.get("x", "0"))
        top: float = float(node.get("y", "0"))
        found.append(
            (
                left,
                top,
                left + float(node.attrib["width"]),
                top + float(node.attrib["height"]),
            )
        )
    return found
