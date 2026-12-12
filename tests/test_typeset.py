import json
from pathlib import Path

import pytest

from tools.content import load_all_texts, load_profile
from tools.typeset import (
    ADVANCES,
    HEAVIER,
    OPTICAL,
    TABLE,
    UNKNOWN,
    Type,
    balanced,
    joined,
    load_advances,
    rows_of,
    width_of,
    wrapped,
)

# the type the table was measured in
MEASURED: Type = Type(size=100, weight=500)
SMALL: Type = Type(size=14, weight=500)


def test_the_table_gives_each_character_one_width() -> None:
    groups: dict[str, str] = json.loads(TABLE.read_text(encoding="utf-8"))
    assert sum(len(characters) for characters in groups.values()) == len(ADVANCES)
    assert all(width > 0 for width in ADVANCES.values())


def test_the_table_knows_every_character_the_pictures_write() -> None:
    profile = load_profile()
    lines: list[str] = [
        profile.name,
        *profile.roles,
        *profile.skills,
        *(button.label for button in profile.buttons),
        *(item for area in profile.stack for item in area.items),
    ]
    for tables in load_all_texts().values():
        lines.extend(
            [
                tables["hero"]["status"],
                tables["hero"]["place"],
                *tables["hero"]["facts"],
            ]
        )
        lines.extend(tables["stack"].values())
        for entry in tables["highlights"].values():
            lines.extend([entry["figure"], entry["caption"]])
    assert {character for line in lines for character in line} <= set(ADVANCES)


def test_a_table_is_read_by_width(tmp_path: Path) -> None:
    table: Path = tmp_path / "advances.json"
    table.write_text('{"500": "ab", "250": " "}', encoding="utf-8")
    assert load_advances(path=table) == {"a": 500, "b": 500, " ": 250}


def test_a_line_is_as_wide_as_its_characters() -> None:
    assert width_of(line="", kind=SMALL) == 0
    assert width_of(line="dbt", kind=SMALL) == pytest.approx(
        sum(width_of(line=character, kind=SMALL) for character in "dbt")
    )


def test_a_small_type_is_drawn_wider_than_its_size_says() -> None:
    large: float = width_of(line="Airflow", kind=MEASURED)
    small: float = width_of(line="Airflow", kind=SMALL)
    assert small == pytest.approx(large * (14 + OPTICAL) / (100 + OPTICAL))
    assert small > large * 14 / 100


def test_a_heavy_type_is_wider() -> None:
    medium: float = width_of(line="Airflow", kind=SMALL)
    semibold: float = width_of(line="Airflow", kind=Type(size=14, weight=600))
    assert semibold == pytest.approx(medium * (1 + 100 * HEAVIER))


def test_a_tight_title_loses_a_part_of_its_size_at_each_letter() -> None:
    loose: float = width_of(line="Dmytro", kind=Type(size=60, weight=600))
    tight: float = width_of(
        line="Dmytro", kind=Type(size=60, weight=600, tracking=-0.02)
    )
    assert loose - tight == pytest.approx(0.02 * 60 * 6)


def test_a_character_the_table_does_not_have_counts_as_a_capital() -> None:
    assert "中" not in ADVANCES
    assert width_of(line="中", kind=MEASURED) == pytest.approx(
        UNKNOWN / 1000 * (100 + OPTICAL)
    )


def test_a_row_takes_items_while_they_fit() -> None:
    assert rows_of(widths=[40, 40, 40], gap=10, room=100) == [[0, 1], [2]]
    # the gap counts: two items of 45 and their gap fill the room exactly
    assert rows_of(widths=[45, 45, 45], gap=10, room=100) == [[0, 1], [2]]
    assert rows_of(widths=[], gap=10, room=100) == []


def test_an_item_wider_than_the_room_has_a_row_of_its_own() -> None:
    assert rows_of(widths=[20, 150, 20], gap=10, room=100) == [[0], [1], [2]]


def test_balanced_rows_leave_no_item_alone_on_the_last_one() -> None:
    widths: list[float] = [20, 20, 20, 20, 20]
    assert rows_of(widths=widths, gap=0, room=80) == [[0, 1, 2, 3], [4]]
    assert balanced(widths=widths, gap=0, room=80) == [[0, 1, 2], [3, 4]]


def test_balanced_rows_are_never_more_than_the_room_needs() -> None:
    widths: list[float] = [30, 50, 20, 60, 10, 40]
    rows: list[list[int]] = balanced(widths=widths, gap=5, room=120)
    assert len(rows) == len(rows_of(widths=widths, gap=5, room=120))
    assert [position for row in rows for position in row] == list(range(len(widths)))
    assert balanced(widths=[], gap=5, room=120) == []
    assert balanced(widths=[150], gap=5, room=120) == [[0]]


def test_items_share_a_line_where_the_room_allows() -> None:
    items: list[str] = ["One fact", "Another fact"]
    whole: float = width_of(line="One fact · Another fact", kind=SMALL)
    assert joined(items=items, separator=" · ", kind=SMALL, room=whole + 0.01) == [
        "One fact · Another fact"
    ]
    assert joined(items=items, separator=" · ", kind=SMALL, room=whole - 1) == items


def test_a_sentence_is_broken_between_its_words() -> None:
    sentence: str = "data scientists and analysts use the VS Code extensions I built"
    lines: list[str] = wrapped(sentence=sentence, kind=SMALL, room=160)
    assert len(lines) > 1
    assert " ".join(lines) == sentence
    assert all(width_of(line=line, kind=SMALL) <= 160 for line in lines)
