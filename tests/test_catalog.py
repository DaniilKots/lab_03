import json
import tempfile
import unittest
from dataclasses import asdict
from pathlib import Path

from route_catalog import (
    CatalogError,
    CorruptedFileError,
    DuplicateIdError,
    InvalidEntityError,
    ItemNotFoundError,
    Route,
    RouteCatalog,
    UnsupportedVersionError,
)


def make_route(route_id="r1", **changes):
    """Возвращает корректный маршрут с заменой указанных полей."""
    data = dict(
        route_id=route_id, name="Центр — Вокзал", category="Автобус", year=2001,
        start_stop="Центр", end_stop="Вокзал", length_km=12.5, stops_count=18,
    )
    data.update(changes)
    return Route(**data)


class RouteTests(unittest.TestCase):
    """Проверки сущности Route."""

    def test_valid_route(self):
        self.assertEqual(make_route().name, "Центр — Вокзал")

    def test_invalid_values(self):
        cases = {
            "route_id": "", "name": "   ", "category": None, "year": 1700,
            "start_stop": "", "end_stop": 5, "length_km": float("nan"),
            "stops_count": 1,
        }
        for field_name, value in cases.items():
            with self.subTest(field=field_name):
                with self.assertRaises(InvalidEntityError):
                    make_route(**{field_name: value})

    def test_bool_and_infinity_rejected(self):
        for changes in ({"year": True}, {"length_km": True}, {"length_km": float("inf")}):
            with self.subTest(changes=changes):
                with self.assertRaises(InvalidEntityError):
                    make_route(**changes)


class CatalogTests(unittest.TestCase):
    """Операции, поиск и порядок обхода каталога."""

    def setUp(self):
        self.catalog = RouteCatalog()
        self.bus = make_route("r1")
        self.tram = make_route("r2", name="Парк — Порт", category="Трамвай")
        self.catalog.add(self.bus)
        self.catalog.add(self.tram)

    def test_add_get_remove(self):
        self.assertIs(self.catalog.get("r1"), self.bus)
        self.catalog.remove("r1")
        self.assertNotIn("r1", self.catalog)
        self.assertEqual(len(self.catalog), 1)
        self.assertEqual(self.catalog.find_by_name("центр"), ())

    def test_errors(self):
        with self.assertRaises(DuplicateIdError):
            self.catalog.add(make_route("r1", name="Другой"))
        with self.assertRaises(ItemNotFoundError):
            self.catalog.get("нет")
        with self.assertRaises(ItemNotFoundError):
            self.catalog.remove("нет")
        with self.assertRaises(InvalidEntityError):
            self.catalog.add("не маршрут")
        self.assertEqual(list(self.catalog), [self.bus, self.tram])

    def test_search(self):
        self.assertEqual(self.catalog.find_by_name("вОКЗ"), (self.bus,))
        self.assertEqual(self.catalog.find_by_category(
            "трамвай"), (self.tram,))
        self.assertEqual(self.catalog.find_by_category("метро"), ())
        self.assertIsInstance(self.catalog.find_by_name(""), tuple)

    def test_protocols_and_order(self):
        self.assertEqual(len(self.catalog), 2)
        self.assertIn("r2", self.catalog)
        self.assertEqual(list(self.catalog), [self.bus, self.tram])
        self.assertEqual(list(self.catalog), [self.bus, self.tram])
        self.catalog.remove("r1")
        self.catalog.add(self.bus)
        self.assertEqual(list(self.catalog), [self.tram, self.bus])


class StorageTests(unittest.TestCase):
    """Сохранение, загрузка и ошибки файла."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "routes.json"
        self.catalog = RouteCatalog()
        self.original = make_route("old")
        self.catalog.add(self.original)

    def write(self, document):
        self.path.write_text(json.dumps(document), encoding="utf-8")

    def assert_load_fails(self, error):
        with self.assertRaises(error):
            self.catalog.load(self.path)
        self.assertEqual(list(self.catalog), [self.original])

    def test_round_trip(self):
        self.catalog.add(make_route("r2", length_km=7))
        self.catalog.save(self.path)
        restored = RouteCatalog()
        restored.load(self.path)
        self.assertEqual(list(restored), list(self.catalog))

    def test_unknown_version(self):
        for version in (2, "1", True, 1.0):
            with self.subTest(version=version):
                self.write({"format_version": version, "items": []})
                self.assert_load_fails(UnsupportedVersionError)

    def test_broken_json(self):
        self.path.write_text(
            '{"format_version": 1, "items": [', encoding="utf-8")
        self.assert_load_fails(CorruptedFileError)

    def test_wrong_structure(self):
        for document in ([], {}, {"format_version": 1}, {"format_version": 1, "items": [1]}):
            with self.subTest(document=document):
                self.write(document)
                self.assert_load_fails(CorruptedFileError)

    def test_partially_damaged_document(self):
        good = asdict(make_route("new"))
        bad_records = (
            {**asdict(make_route("x")), "stops_count": -1},
            {"route_id": "x"},
            good,
        )
        for bad in bad_records:
            with self.subTest(bad=bad):
                self.write({"format_version": 1, "items": [good, bad]})
                self.assert_load_fails(CorruptedFileError)

    def test_missing_file(self):
        self.assert_load_fails(FileNotFoundError)

    def test_common_base_error(self):
        self.path.write_text("мусор", encoding="utf-8")
        self.assert_load_fails(CatalogError)


if __name__ == "__main__":
    unittest.main()
