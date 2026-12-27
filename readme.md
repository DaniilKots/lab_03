# Каталог транспортных маршрутов

## Структура проекта

```
lab3_routes/
├── main.py                 запуск программы и меню
├── data.json               сохранённые данные
├── README.md               описание проекта
├── route_catalog/
│   ├── __init__.py         подключение классов
│   ├── models.py           маршрут и проверка полей
│   ├── catalog.py          операции с каталогом
│   └── exceptions.py       ошибки
└── tests/
    ├── __init__.py         пакет тестов
    └── test_catalog.py     тесты
```

## Функции

- добавление, получение и удаление маршрута;
- поиск по ID, названию и категории;
- вывод всех маршрутов;
- сохранение и загрузка из JSON.

## Как запускать

Нужен Python 3.10 или новее. В папке `lab3_routes` выполнить:

```
python3 main.py
```

## Где хранятся данные

В файле `data.json` рядом с `main.py`. Он обновляется после добавления и удаления маршрута.

## Запуск тестов

В папке `lab3_routes` один раз создать окружение и установить pytest:

```
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install pytest
```

Запуск тестов:

```
python3 -m pytest -v
```

В новом окне терминала перед запуском снова выполнить `source .venv/bin/activate`.

## Ошибки

- `CatalogError`: общая ошибка каталога;
- `InvalidEntityError`: неверные данные маршрута;
- `DuplicateIdError`: такой ID уже есть;
- `ItemNotFoundError`: маршрут не найден;
- `UnsupportedVersionError`: неизвестная версия файла;
- `CorruptedFileError`: повреждённый файл.