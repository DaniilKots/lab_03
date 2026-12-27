class CatalogError(Exception):
    """Базовая ошибка каталога."""


class InvalidEntityError(CatalogError):
    """Неверные данные маршрута."""


class DuplicateIdError(CatalogError):
    """Маршрут с таким ID уже есть."""


class ItemNotFoundError(CatalogError):
    """Маршрут не найден."""


class UnsupportedVersionError(CatalogError):
    """Неподдерживаемая версия формата."""


class CorruptedFileError(CatalogError):
    """Повреждённый файл."""
