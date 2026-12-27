import json
from collections.abc import Iterator
from dataclasses import asdict, fields
from pathlib import Path

from .exceptions import (
    CorruptedFileError,
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
    UnsupportedVersionError,
)
from .models import Route

FORMAT_VERSION = 1


class RouteCatalog:
    """Каталог маршрутов.

    Порядок итерации и результатов поиска: порядок добавления.
    Удалённый и добавленный заново маршрут оказывается в конце.
    """

    def __init__(self) -> None:
        """Создаёт пустой каталог."""
        self._items: dict[str, Route] = {}

    def add(self, item: Route) -> None:
        """Добавляет маршрут с уникальным ID."""
        if not isinstance(item, Route):
            raise InvalidEntityError("в каталог можно добавить только Route")
        if item.route_id in self._items:
            raise DuplicateIdError(f"маршрут с ID {item.route_id!r} уже есть")
        self._items[item.route_id] = item

    def get(self, item_id: str) -> Route:
        """Возвращает маршрут по ID."""
        try:
            return self._items[item_id]
        except KeyError:
            raise ItemNotFoundError(f"маршрут {item_id!r} не найден") from None

    def remove(self, item_id: str) -> None:
        """Удаляет маршрут по ID."""
        self.get(item_id)
        del self._items[item_id]

    def find_by_category(self, category: str) -> tuple[Route, ...]:
        """Точное совпадение категории без учёта регистра."""
        wanted = category.casefold()
        return tuple(r for r in self if r.category.casefold() == wanted)

    def find_by_name(self, query: str) -> tuple[Route, ...]:
        """Поиск подстроки в названии без учёта регистра.

        Пустой запрос возвращает все маршруты.
        """
        wanted = query.casefold()
        return tuple(r for r in self if wanted in r.name.casefold())

    def __len__(self) -> int:
        """Возвращает число маршрутов."""
        return len(self._items)

    def __iter__(self) -> Iterator[Route]:
        """Обходит копию списка маршрутов в порядке добавления."""
        return iter(tuple(self._items.values()))

    def __contains__(self, item_id: object) -> bool:
        """Проверяет, есть ли маршрут с таким ID."""
        return item_id in self._items

    def save(self, path: str | Path) -> None:
        """Сохраняет каталог в JSON-файл."""
        document = {
            "format_version": FORMAT_VERSION,
            "items": [asdict(route) for route in self],
        }
        text = json.dumps(document, ensure_ascii=False, indent=2)
        Path(path).write_text(text, encoding="utf-8")

    def load(self, path: str | Path) -> None:
        """Заменяет содержимое каталога данными из файла.

        При любой ошибке каталог не меняется. Если файл не удаётся открыть,
        возникает обычный OSError (например, FileNotFoundError).
        """
        try:
            document = json.loads(Path(path).read_text(encoding="utf-8"))
        except (ValueError, RecursionError) as error:
            raise CorruptedFileError(
                f"не удалось разобрать JSON: {error}") from error

        loaded = self._parse(document)
        self._items = loaded._items

    @staticmethod
    def _parse(document: object) -> "RouteCatalog":
        """Проверяет документ и собирает из него новый каталог."""
        if not isinstance(document, dict) or "format_version" not in document:
            raise CorruptedFileError(
                "в корне нужен объект с полем format_version")

        version = document["format_version"]
        if type(version) is not int or version != FORMAT_VERSION:
            raise UnsupportedVersionError(
                f"версия формата {version!r} не поддерживается")

        records = document.get("items")
        if not isinstance(records, list):
            raise CorruptedFileError("поле items должно быть списком")

        expected = {field.name for field in fields(Route)}
        result = RouteCatalog()
        for number, record in enumerate(records):
            if not isinstance(record, dict) or set(record) != expected:
                raise CorruptedFileError(
                    f"запись {number}: неверный набор полей")
            try:
                result.add(Route(**record))
            except (InvalidEntityError, DuplicateIdError) as error:
                raise CorruptedFileError(
                    f"запись {number}: {error}") from error
        return result
