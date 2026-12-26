# -*- coding: utf-8 -*-
"""Исправленный скрипт (ЛР 11, Этап 2).

Вариант: Closure_6 — «Корзина покупок (Shopping Cart)».
Все 7 багов найдены через отладчик и исправлены.
"""


import functools
from typing import Callable, List, Dict, Any

Item = Dict[str, Any]
Operation = Callable[[List[Item]], List[Item]]


# ============================================================
# ЗАДАНИЕ 1. Фабрика операций с товарами
# ============================================================

def create_discount_applier(percent: float) -> Operation:
    """Возвращает операцию, применяющую скидку percent% к цене каждого товара."""
    def discount_applier(items: List[Item]) -> List[Item]:
        result = []
        for item in items:
            new_item = dict(item)
            new_item['price'] = item['price'] * (1 - percent / 100)
            result.append(new_item)
        return result
    discount_applier.__name__ = f"discount_applier({percent}%)"
    return discount_applier


def create_category_filter(category: str) -> Operation:
    """Возвращает операцию, оставляющую только товары заданной категории."""
    def category_filter(items: List[Item]) -> List[Item]:
        # БАГ 1 (исправлен): ключ 'type' вместо 'category'
        return [item for item in items if item.get('category', '') == category]
    category_filter.__name__ = f"category_filter('{category}')"
    return category_filter


def create_tax_calculator(rate: float) -> Operation:
    """Возвращает операцию, прибавляющую налог rate (в долях) к цене каждого товара."""
    def tax_calculator(items: List[Item]) -> List[Item]:
        result = []
        for item in items:
            new_item = dict(item)
            # БАГ 2 (исправлен): было item['price'] + rate*100
            new_item['price'] = item['price'] * (1 + rate)
            result.append(new_item)
        return result
    tax_calculator.__name__ = f"tax_calculator(rate={rate})"
    return tax_calculator


def create_pipeline(operations: List[Operation]) -> Operation:
    """Возвращает функцию, применяющую список операций последовательно (слева направо)."""
    def pipeline(items: List[Item]) -> List[Item]:
        result = items
        # БАГ 3 (исправлен): было `operations * 2` — каждая операция применялась дважды
        for op in operations:
            result = op(result)
        return result
    pipeline.__name__ = "pipeline"
    return pipeline


# ============================================================
# ЗАДАНИЕ 2. Декораторы
# ============================================================

def log_calls(func: Callable) -> Callable:
    """Декоратор, логирующий вызовы функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        result = func(*args, **kwargs)
        print(f"[LOG] {func.__name__}(args={args}, kwargs={kwargs}) -> {result}")
        return result
    return wrapper


def count_calls(func: Callable) -> Callable:
    """Декоратор, считающий количество вызовов функции."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        wrapper.call_count += 1
        return func(*args, **kwargs)
    wrapper.call_count = 0
    return wrapper


def retry(times: int = 3) -> Callable:
    """Декоратор с параметром: повторяет вызов функции до times раз при исключении."""
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            last_exception = None
            for attempt in range(times):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_exception = e
                    print(f"[RETRY] Попытка {attempt + 1}/{times} не удалась: {e}")
            raise last_exception
        return wrapper
    return decorator


# ============================================================
# ЗАДАНИЕ 3. Класс-корзина покупок
# ============================================================

class ShoppingCart:
    """Класс-корзина покупок, хранящая список товаров и применяющая к ним операции."""

    # БАГ 4 (исправлен): mutable-аргумент по умолчанию [] — все корзины делили один список
    # БАГ 5 (исправлен): история не копировалась — self._history = history (ссылка)
    def __init__(self, items: List[Item], history: List[str] = None):
        self._items = list(items)
        self._history = list(history) if history else []

    def __call__(self, operation: Callable) -> None:
        """Применяет операцию к товарам, мутирует объект, обновляет историю."""
        self._items = operation(self._items)
        name = getattr(operation, '__name__', str(operation))
        self._history.append(name)

    def __len__(self) -> int:
        return len(self._items)

    # БАГ 6 (исправлен): возвращалось str(len(self._items)) вместо превью товаров
    def __str__(self) -> str:
        preview = self._items[:3]
        lines = [
            f"  - {i.get('name', '?')} ({i.get('category', '?')}), {i.get('price', '?')} руб."
            for i in preview
        ]
        result = "Корзина:\n" + "\n".join(lines)
        if len(self._items) > 3:
            result += f"\n  ... и ещё {len(self._items) - 3} товаров"
        return result

    def history(self) -> List[str]:
        return list(self._history)

    @property
    def items(self) -> List[Item]:
        return list(self._items)


# ============================================================
# ЗАДАНИЕ 4. Класс-конвейер оформления заказа
# ============================================================

class CheckoutPipeline:
    """Класс-конвейер, применяющий список операций к товарам последовательно."""

    def __init__(self, operations: List[Operation]):
        self._operations = list(operations)

    def process(self, items: List[Item]) -> List[Item]:
        """Применяет все операции последовательно с логированием."""
        current = list(items)
        for op in self._operations:
            name = getattr(op, '__name__', str(op))
            current = op(current)
            print(f"[{name}] товаров: {len(current)}")
        print(f"[FINAL] Итоговый результат: {len(current)} товаров")
        # БАГ 7 (исправлен): было `return sorted(current, key=...)` — нарушался исходный порядок
        return current

    def __len__(self) -> int:
        return len(self._operations)

    def __iter__(self):
        return iter(self._operations)


# ============================================================
# Тестовые данные
# ============================================================

ITEMS = [
    {"name": "Ноутбук",       "category": "электроника", "price": 1000.0},
    {"name": "Мышка",         "category": "электроника", "price": 50.0},
    {"name": "Книга",         "category": "канцелярия",  "price": 20.0},
    {"name": "Ручка",         "category": "канцелярия",  "price": 5.0},
    {"name": "Монитор",       "category": "электроника", "price": 300.0},
]


# ============================================================
# ДЕМОНСТРАЦИЯ
# ============================================================

if __name__ == "__main__":
    print("=" * 60)
    print("Тестирование исправленного скрипта (Closure_6)")
    print("=" * 60)

    # Тест 1: Скидка 20%
    print("\n--- Тест 1: Скидка 20% на товар за 100 ---")
    discount = create_discount_applier(20.0)
    result = discount([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Цена после скидки: {result[0]['price']} (ожидаем 80.0)")

    # Тест 2: Фильтр по категории
    print("\n--- Тест 2: Фильтр по категории 'электроника' ---")
    cf = create_category_filter("электроника")
    result = cf(ITEMS)
    print(f"Товаров категории 'электроника': {len(result)} (ожидаем 3)")

    # Тест 3: Налог 20%
    print("\n--- Тест 3: Налог 20% на товар за 100 ---")
    tax = create_tax_calculator(0.2)
    result = tax([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Цена с налогом: {result[0]['price']} (ожидаем 120.0)")

    # Тест 4: Конвейер [скидка, налог]
    print("\n--- Тест 4: Конвейер [скидка 10%, налог 20%] ---")
    pipeline = create_pipeline([
        create_discount_applier(10.0),
        create_tax_calculator(0.2),
    ])
    result = pipeline([{"name": "Тест", "category": "x", "price": 100.0}])
    print(f"Итоговая цена: {result[0]['price']} (ожидаем 108.0)")

    # Тест 5: Независимость объектов
    print("\n--- Тест 5: Независимость объектов ---")
    cart1 = ShoppingCart(ITEMS)
    cart2 = ShoppingCart(ITEMS)
    cart1(create_discount_applier(10.0))
    print(f"История cart1: {cart1.history()}")
    print(f"История cart2: {cart2.history()} (ожидаем [])")

    # Тест 6: __str__
    print("\n--- Тест 6: __str__ ---")
    cart = ShoppingCart(ITEMS)
    print(f"str(cart):")
    print(cart)

    # Тест 7: Конвейер не сортирует товары
    print("\n--- Тест 7: Конвейер не сортирует товары ---")
    cp = CheckoutPipeline([create_discount_applier(10.0)])
    result = cp.process(ITEMS)
    names = [item['name'] for item in result]
    print(f"Порядок товаров: {names}")
    print("Ожидаем: исходный порядок (Ноутбук, Мышка, Книга, ...)")

    print("\n" + "=" * 60)
