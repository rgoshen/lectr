"""Format-independent representation of a book."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Chapter:
    title: str
    text: str


@dataclass(frozen=True)
class Book:
    title: str
    author: str
    cover: bytes | None = None
    chapters: tuple[Chapter, ...] = ()
