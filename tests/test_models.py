import pytest

from src.base_entity import BaseEntity
from src.base_product import BaseProduct
from src.custom_exceptions import ZeroQuantityProductError
from src.models import Category, LawnGrass, Product, ProductIterator, Smartphone
from src.order import Order


class TestProduct:
    def test_product_initialization(self):
        product = Product("Test Phone", "Description", 1000.0, 5)
        assert product.name == "Test Phone"
        assert product.description == "Description"
        assert product.price == 1000.0
        assert product.stock == 5

    def test_product_price_setter_positive(self):
        p = Product("Test", "Desc", 100.0, 5)
        p.price = 200.0
        assert p.price == 200.0

    def test_product_price_setter_negative(self):
        p = Product("Test", "Desc", 100.0, 5)
        p.price = -10.0
        assert p.price == 100.0

    def test_product_price_lower_with_confirmation(self, monkeypatch):
        p = Product("Test", "Desc", 500.0, 5)
        monkeypatch.setattr("builtins.input", lambda _: "y")
        p.price = 300.0
        assert p.price == 300.0

    def test_product_price_lower_declined(self, monkeypatch):
        p = Product("Test", "Desc", 500.0, 5)
        monkeypatch.setattr("builtins.input", lambda _: "n")
        p.price = 300.0
        assert p.price == 500.0

    def test_product_price_lower_any_other_input_declined(self, monkeypatch):
        p = Product("Test", "Desc", 500.0, 5)
        monkeypatch.setattr("builtins.input", lambda _: "что-то непонятное")
        p.price = 300.0
        assert p.price == 500.0

    def test_product_str(self):
        p = Product("Samsung Galaxy S23 Ultra", "256GB", 180000.0, 5)
        assert str(p) == "Samsung Galaxy S23 Ultra, 180000.00 руб. Остаток: 5 шт."

    def test_product_str_zero_stock(self):
        with pytest.raises(ValueError, match="Товар с нулевым количеством не может быть добавлен"):
            Product("Пустой товар", "Нет в наличии", 500.0, 0)

    def test_product_str_large_values(self):
        p = Product("Дорогой товар", "Описание", 99999999.0, 1000000)
        result = str(p)
        assert "99999999.00 руб." in result
        assert "1000000 шт." in result

    def test_product_add_basic(self):
        a = Product("Товар A", "Описание", 100.0, 10)
        b = Product("Товар B", "Описание", 200.0, 2)
        assert a + b == 1400.0

    def test_product_add_zero_stock(self):
        with pytest.raises(ValueError, match="Товар с нулевым количеством не может быть добавлен"):
            Product("Товар A", "Описание", 100.0, 0)

    def test_product_add_both_zero_stock(self):
        with pytest.raises(ValueError, match="Товар с нулевым количеством не может быть добавлен"):
            Product("Товар B", "Описание", 200.0, 0)

    def test_product_add_type_error(self):
        a = Product("Товар A", "Описание", 100.0, 10)
        with pytest.raises(TypeError):
            _ = a + "не товар"

    def test_product_add_type_error_int(self):
        a = Product("Товар A", "Описание", 100.0, 10)
        with pytest.raises(TypeError):
            _ = a + 42


class TestCategory:
    @pytest.fixture(autouse=True)
    def reset_counters(self):
        Category.product_count = 0
        Category.category_count = 0

    def test_category_creation(self):
        cat = Category("Phones", "All phones")
        assert Category.product_count == 0
        assert Category.category_count == 1
        assert len(cat._Category__products) == 0

    def test_add_product_updates_count_and_list(self):
        cat = Category("TVs", "All TVs")
        p1 = Product("TV 1", "Desc", 5000.0, 1)
        cat.add_product(p1)
        assert Category.product_count == 1
        assert Category.category_count == 1
        assert len(cat._Category__products) == 1

    def test_multiple_products_update_count_correctly(self):
        cat = Category("Laptops", "All laptops")
        p1 = Product("Laptop 1", "Desc", 1000.0, 1)
        p2 = Product("Laptop 2", "Desc", 1200.0, 1)
        cat.add_product(p1)
        cat.add_product(p2)
        assert Category.product_count == 2
        assert Category.category_count == 1
        assert len(cat._Category__products) == 2

    def test_category_products_getter_returns_list(self):
        cat = Category("Phones", "All phones")
        p = Product("Phone", "Good phone", 1000.0, 10)
        cat.add_product(p)
        result = cat.products
        assert isinstance(result, list)
        assert len(result) == 1
        assert result[0] is p

    def test_category_new_product_classmethod(self):
        data = {
            "name": "Phone",
            "description": "Good phone",
            "price": 1000.0,
            "stock": 10,
        }
        p = Category.new_product(data)
        assert isinstance(p, Product)
        assert p.name == "Phone"
        assert p.price == 1000.0
        assert p.stock == 10

    def test_category_str_empty(self):
        cat = Category("Пустая", "Нет товаров")
        assert str(cat) == "Пустая, количество продуктов: 0 шт."

    def test_category_str_with_products(self):
        p1 = Product("Телефон 1", "Описание", 1000.0, 5)
        p2 = Product("Телефон 2", "Описание", 2000.0, 10)
        cat = Category("Смартфоны", "Все смартфоны", [p1, p2])
        assert str(cat) == "Смартфоны, количество продуктов: 15 шт."

    def test_category_str_single_product(self):
        p = Product("Только один", "Описание", 500.0, 3)
        cat = Category("Категория", "Описание", [p])
        assert str(cat) == "Категория, количество продуктов: 3 шт."


class TestProductIterator:
    """Тесты для вспомогательного класса-итератора."""

    def test_iterate_over_products(self):
        p1 = Product("Phone 1", "Desc", 1000.0, 2)
        p2 = Product("Phone 2", "Desc", 2000.0, 3)
        p3 = Product("Phone 3", "Desc", 3000.0, 4)
        cat = Category("Phones", "All phones", [p1, p2, p3])

        iterator = ProductIterator(cat)
        result = list(iterator)
        assert result == [p1, p2, p3]

    def test_iterate_empty_category(self):
        cat = Category("Empty", "No products")
        iterator = ProductIterator(cat)
        result = list(iterator)
        assert result == []

    def test_iterate_single_product(self):
        p = Product("Single", "Desc", 100.0, 1)
        cat = Category("One", "Single product", [p])
        iterator = ProductIterator(cat)
        result = list(iterator)
        assert result == [p]

    def test_iterator_stop_iteration(self):
        p1 = Product("Phone 1", "Desc", 1000.0, 2)
        cat = Category("Phones", "All phones", [p1])
        iterator = ProductIterator(cat)

        first = next(iterator)
        assert first is p1

        with pytest.raises(StopIteration):
            next(iterator)

    def test_iterator_is_iterable(self):
        p1 = Product("Phone 1", "Desc", 1000.0, 2)
        p2 = Product("Phone 2", "Desc", 2000.0, 3)
        cat = Category("Phones", "All phones", [p1, p2])

        iterator = ProductIterator(cat)
        assert iter(iterator) is iterator

    def test_iterator_in_for_loop(self):
        p1 = Product("Phone 1", "Desc", 1000.0, 2)
        p2 = Product("Phone 2", "Desc", 2000.0, 3)
        p3 = Product("Phone 3", "Desc", 3000.0, 4)
        cat = Category("Phones", "All phones", [p1, p2, p3])

        collected = []
        for product in ProductIterator(cat):
            collected.append(product)

        assert collected == [p1, p2, p3]

    def test_iterator_does_not_modify_category(self):
        p1 = Product("Phone 1", "Desc", 1000.0, 2)
        p2 = Product("Phone 2", "Desc", 2000.0, 3)
        cat = Category("Phones", "All phones", [p1, p2])

        iterator = ProductIterator(cat)
        list(iterator)

        assert len(cat.products) == 2


@pytest.fixture
def smartphone() -> Smartphone:
    return Smartphone(
        "iPhone 15 Pro", "Флагман Apple", 99999.0, 5,
        efficiency="A17 Pro", model="iPhone 15 Pro", memory=256, color="черный",
    )


@pytest.fixture
def smartphone2() -> Smartphone:
    return Smartphone(
        "Galaxy S24", "Флагман Samsung", 79999.0, 3,
        efficiency="Snapdragon 8 Gen 3", model="Galaxy S24", memory=256, color="белый",
    )


@pytest.fixture
def lawn_grass() -> LawnGrass:
    return LawnGrass(
        "Газонная трава", "Универсальный газон", 500.0, 10,
        country="Россия", germination_period=14, color="зелёный",
    )


@pytest.fixture
def category() -> Category:
    return Category("Смартфоны", "Мобильные телефоны")


def test_smartphone_inheritance(smartphone):
    assert isinstance(smartphone, Product)


def test_lawn_grass_inheritance(lawn_grass):
    assert isinstance(lawn_grass, Product)


def test_smartphone_attributes(smartphone):
    assert smartphone.efficiency == "A17 Pro"
    assert smartphone.model == "iPhone 15 Pro"
    assert smartphone.memory == 256
    assert smartphone.color == "черный"


def test_lawn_grass_attributes(lawn_grass):
    assert lawn_grass.country == "Россия"
    assert lawn_grass.germination_period == 14
    assert lawn_grass.color == "зелёный"


def test_add_same_class_products(smartphone, smartphone2):
    # 99999 * 5 + 79999 * 3 = 739992.0
    assert smartphone + smartphone2 == 739992.0


def test_add_same_grass(lawn_grass):
    grass2 = LawnGrass(
        "Газон", "Спортивный", 300.0, 4,
        country="Германия", germination_period=10, color="тёмно-зелёный",
    )
    assert lawn_grass + grass2 == 500.0 * 10 + 300.0 * 4


def test_add_different_classes_raises(smartphone, lawn_grass):
    with pytest.raises(TypeError):
        smartphone + lawn_grass


def test_add_child_with_parent_raises(smartphone):
    simple_product = Product("Яблоко", "Просто продукт", 100.0, 2)
    with pytest.raises(TypeError):
        smartphone + simple_product


def test_add_product_to_category(category, smartphone):
    category.add_product(smartphone)
    assert smartphone in category.products
    assert Category.product_count == category.product_count


def test_add_child_classes_to_category(category, smartphone, lawn_grass):
    category.add_product(smartphone)
    category.add_product(lawn_grass)
    assert len(category.products) == 2


def test_add_non_product_raises(category):
    with pytest.raises(TypeError):
        category.add_product("строка")


def test_add_none_raises(category):
    with pytest.raises(TypeError):
        category.add_product(None)


def test_base_product_is_abstract():
    """Абстрактный класс нельзя создать напрямую."""
    with pytest.raises(TypeError):
        BaseProduct("x", "y", 1, 1)


def test_inheritance_chain():
    """Проверка цепочки наследования."""
    assert issubclass(Product, BaseProduct)
    assert issubclass(Smartphone, Product)
    assert issubclass(LawnGrass, Product)


def test_mixin_prints_creation_info(capsys):
    """Миксин печатает класс и параметры при создании."""
    Product("Продукт1", "Описание продукта", 1200, 10)
    captured = capsys.readouterr()
    assert "Product('Продукт1', 'Описание продукта', 1200, 10)" in captured.out


def test_mixin_repr():
    """__repr__ возвращает строку вида Класс(параметры)."""
    product = Product("Тест", "Описание", 100, 5)
    assert repr(product) == "Product('Тест', 'Описание', 100, 5)"


def test_mixin_prints_for_smartphone(capsys):
    """Для наследника миксин печатает имя его класса."""
    Smartphone("iPhone", "флагман", 210000, 8,
               "A17 Pro", "15 Pro", 256, "титан")
    captured = capsys.readouterr()
    assert captured.out.startswith("Smartphone(")
    assert "'iPhone'" in captured.out and "210000" in captured.out


def test_order_creation():
    product = Product("Тест", "Описание", 100, 5)
    order = Order("Заказ 1", "Покупка теста", product, 3)
    assert order.product is product
    assert order.quantity == 3
    assert order.total_cost == 300


def test_order_total_cost_recalculates():
    product = Product("Тест", "Описание", 100, 5)
    order = Order("Заказ 1", "Покупка", product, 2)
    assert order.total_cost == 200
    product.price = 150
    assert order.total_cost == 300


def test_order_str():
    product = Product("Тест", "Описание", 100, 5)
    order = Order("Заказ 1", "Покупка", product, 2)
    assert "Тест" in str(order)
    assert "200.00 руб." in str(order)


def test_order_rejects_non_product():
    with pytest.raises(TypeError):
        Order("Заказ 1", "Покупка", "не товар", 2)


def test_order_rejects_zero_quantity():
    product = Product("Тест", "Описание", 100, 5)
    with pytest.raises(ValueError):
        Order("Заказ 1", "Покупка", product, 0)


def test_order_accepts_inherited_products():
    phone = Smartphone("iPhone", "флагман", 210000, 8,
                       "A17 Pro", "15 Pro", 256, "титан")
    order = Order("Заказ телефона", "Покупка", phone, 1)
    assert order.total_cost == 210000


def test_category_is_base_entity():
    assert issubclass(Category, BaseEntity)
    assert issubclass(Order, BaseEntity)


def test_base_entity_is_abstract():
    with pytest.raises(TypeError):
        BaseEntity("имя", "описание")


def test_product_zero_stock_raises_value_error():
    with pytest.raises(ValueError, match="Товар с нулевым количеством не может быть добавлен"):
        Product("Тест", "Описание", 100, 0)


def test_product_zero_stock_does_not_increment_count():
    count_before = Category.product_count
    with pytest.raises(ValueError):
        Product("Тест", "Описание", 100, 0)
    assert Category.product_count == count_before


def test_average_price_empty_category():
    category = Category("Пустая", "Нет товаров")
    assert category.average_price() == 0


def test_average_price_single_product():
    category = Category("Одна", "Один товар")
    category.add_product(Product("Товар1", "Описание", 100, 5))
    assert category.average_price() == 100


def test_average_price_multiple_products():
    category = Category("Много", "Несколько товаров")
    category.add_product(Product("Товар1", "Описание", 100, 5))
    category.add_product(Product("Товар2", "Описание", 200, 3))
    assert category.average_price() == 150


def test_average_price_ignores_stock():
    category = Category("Проверка", "Разные остатки")
    category.add_product(Product("Товар1", "Описание", 100, 10))
    category.add_product(Product("Товар2", "Описание", 100, 1))
    assert category.average_price() == 100


def test_category_add_zero_stock_product(capsys):
    product = Product("Тест", "Описание", 100, 5)
    product.stock = 0
    category = Category("К", "Описание")
    count_before = Category.product_count

    category.add_product(product)

    captured = capsys.readouterr()
    assert "Товар с нулевым количеством не может быть добавлен" in captured.out
    assert "Обработка добавления товара завершена" in captured.out
    assert "Товар добавлен" not in captured.out
    assert Category.product_count == count_before
    assert category.products == []


def test_category_add_product_success_messages(capsys):
    category = Category("К", "Описание")
    category.add_product(Product("Тест", "Описание", 100, 5))
    captured = capsys.readouterr()
    assert "Товар добавлен" in captured.out
    assert "Обработка добавления товара завершена" in captured.out


def test_category_add_non_product_still_raises(capsys):
    category = Category("К", "Описание")
    with pytest.raises(TypeError):
        category.add_product("не товар")
    captured = capsys.readouterr()
    assert "Обработка добавления товара завершена" in captured.out


def test_order_zero_quantity_raises_custom_exception(capsys):
    product = Product("Тест", "Описание", 100, 5)
    with pytest.raises(ZeroQuantityProductError):
        Order("З", "Описание", product, 0)
    captured = capsys.readouterr()
    assert "Товар с нулевым количеством не может быть добавлен" in captured.out
    assert "Обработка добавления товара завершена" in captured.out


def test_order_success_messages(capsys):
    product = Product("Тест", "Описание", 100, 5)
    Order("З", "Описание", product, 2)
    captured = capsys.readouterr()
    assert "Товар добавлен" in captured.out
    assert "Обработка добавления товара завершена" in captured.out


def test_custom_exception_is_value_error():
    assert issubclass(ZeroQuantityProductError, ValueError)
