"""What the tests of the pictures share: reading an SVG the tools have drawn."""

from xml.etree import ElementTree as ET

SVG = "{http://www.w3.org/2000/svg}"


def parsed(svg: str) -> ET.Element:
    # the picture is the one this repository has just drawn
    return ET.fromstring(svg)  # noqa: S314


def title(svg: str) -> str | None:
    """What a screen reader says in place of the picture."""
    return parsed(svg=svg).findtext(f"{SVG}title")


def lines(svg: str) -> list[list[ET.Element]]:
    """The lines of a picture, in the order it draws them, each as the <text>
    elements that write it: one, or one per colour in a group without attribute."""
    found: list[list[ET.Element]] = []
    waiting: list[ET.Element] = [parsed(svg=svg)]
    while waiting:
        node: ET.Element = waiting.pop()
        if node.tag == f"{SVG}text":
            found.append([node])
        elif node.tag == f"{SVG}g" and not node.attrib:
            found.append(list(node))
        else:
            # the last one waiting is read first: the children in their order
            waiting.extend(reversed(node))
    return found


def written(svg: str) -> list[str]:
    """The lines of a picture as they are read: a space between two colours."""
    return [" ".join(part.text or "" for part in line) for line in lines(svg=svg)]


def spans(svg: str) -> list[tuple[float, float]]:
    """Where each line begins and ends, from the left of the picture."""
    return [
        (
            float(line[0].attrib["x"]),
            float(line[-1].attrib["x"]) + float(line[-1].attrib["textLength"]),
        )
        for line in lines(svg=svg)
    ]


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
