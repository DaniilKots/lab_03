from dataclasses import dataclass
from datetime import date

from .exceptions import InvalidEntityError

MIN_YEAR = 1800
MAX_LENGTH_KM = 10_000


@dataclass(frozen=True)
class Route:
    """Транспортный маршрут. Объект неизменяем.

    Атрибуты: category хранит вид транспорта, year — год открытия,
    length_km — длину в километрах. У кольцевого маршрута start_stop
    и end_stop совпадают.
    """

    route_id: str
    name: str
    category: str
    year: int
    start_stop: str
    end_stop: str
    length_km: float
    stops_count: int

    def __post_init__(self) -> None:
        """Проверяет поля и вызывает InvalidEntityError при нарушении."""
        for field_name in ("route_id", "name", "category", "start_stop", "end_stop"):
            value = getattr(self, field_name)
            if not isinstance(value, str) or not value.strip():
                raise InvalidEntityError(
                    f"{field_name}: нужна непустая строка")

        if type(self.year) is not int or not MIN_YEAR <= self.year <= date.today().year:
            raise InvalidEntityError(
                f"year: нужно целое от {MIN_YEAR} до текущего года")

        if type(self.length_km) not in (int, float) or not 0 < self.length_km <= MAX_LENGTH_KM:
            raise InvalidEntityError(
                f"length_km: нужно число от 0 (не включая) до {MAX_LENGTH_KM}")

        if type(self.stops_count) is not int or self.stops_count < 2:
            raise InvalidEntityError("stops_count: нужно целое не меньше 2")
