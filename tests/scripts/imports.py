from __future__ import annotations

from dataclasses import dataclass

from sibling import VALUE


@dataclass
class Item:
    value: str


if __name__ == "__django_script__":
    print(Item(VALUE).value)
