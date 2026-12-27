"""Запуск программы и меню."""

from pathlib import Path

from route_catalog import CatalogError, Route, RouteCatalog

DATA_FILE = Path(__file__).with_name("data.json")

MENU = """
1. Показать все маршруты
2. Добавить маршрут
3. Найти по ID
4. Найти по названию
5. Найти по категории
6. Удалить маршрут
0. Выход"""


def show(routes) -> None:
    """Печатает маршруты."""
    if not routes:
        print("Маршруты не найдены.")
    for r in routes:
        print(f"[{r.route_id}] {r.name} | {r.category}, с {r.year} г. | "
              f"{r.start_stop} → {r.end_stop} | {r.length_km} км, "
              f"остановок: {r.stops_count}")


def read_route() -> Route:
    """Создаёт маршрут из введённых пользователем данных."""
    route_id = input("ID: ").strip()
    name = input("Название: ").strip()
    category = input("Категория (вид транспорта): ").strip()
    year = int(input("Год открытия: "))
    start_stop = input("Начальная остановка: ").strip()
    end_stop = input("Конечная остановка: ").strip()
    length_km = float(input("Длина, км: ").replace(",", "."))
    stops_count = int(input("Число остановок: "))
    return Route(route_id, name, category, year,
                 start_stop, end_stop, length_km, stops_count)


def main() -> None:
    """Загружает каталог и запускает меню."""
    catalog = RouteCatalog()
    try:
        if DATA_FILE.exists():
            catalog.load(DATA_FILE)
    except (CatalogError, OSError) as error:
        print(f"Не удалось загрузить {DATA_FILE.name}: {error}")
        return

    while True:
        print(MENU)
        try:
            choice = input("Выбор: ").strip()
            if choice == "0":
                break
            elif choice == "1":
                show(tuple(catalog))
            elif choice == "2":
                catalog.add(read_route())
                catalog.save(DATA_FILE)
                print("Маршрут добавлен и сохранён.")
            elif choice == "3":
                show((catalog.get(input("ID: ").strip()),))
            elif choice == "4":
                show(catalog.find_by_name(input("Часть названия: ").strip()))
            elif choice == "5":
                show(catalog.find_by_category(input("Категория: ").strip()))
            elif choice == "6":
                catalog.remove(input("ID: ").strip())
                catalog.save(DATA_FILE)
                print("Маршрут удалён.")
            else:
                print("Нет такого пункта.")
        except ValueError:
            print("Ошибка: нужно ввести число.")
        except (CatalogError, OSError) as error:
            print(f"Ошибка: {error}")
        except (EOFError, KeyboardInterrupt):
            print()
            break


if __name__ == "__main__":
    main()
