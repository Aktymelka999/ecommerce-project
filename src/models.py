from abc import ABC
from typing import Any, Dict, List, Optional

from src.base_entity import BaseEntity
from src.base_product import BaseProduct
from src.custom_exceptions import ZeroQuantityProductError
from src.mixin import CreationMixin


class Product(CreationMixin, BaseProduct, ABC):
    def __init__(self, name: str, description: str, price: float, stock: int) -> None:
        if stock == 0:
            raise ValueError("Товар с нулевым количеством не может быть добавлен")
        super().__init__(name, description, price, stock)
        self.name = name
        self.description = description
        self._price = price
        self.stock = stock

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, new_price: float) -> None:
        if new_price <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return

        if new_price < self._price:
            response = input(
                f"Цена понижается с {self._price} до {new_price}. "
                f"Подтвердить (y/n)? "
            ).strip().lower()
            if response != "y":
                print("Изменение цены отменено.")
                return

        self._price = new_price

    def __str__(self) -> str:
        return f"{self.name}, {self._price:.2f} руб. Остаток: {self.stock} шт."

    def __add__(self, other: "Product") -> float:
        if type(self) is not type(other):
            raise TypeError("Складывать можно только товары одного класса")
        return (self._price * self.stock) + (other._price * other.stock)

    @classmethod
    def new_product(
        cls,
        data: Dict[str, Any],
        products: Optional[List["Product"]] = None,
    ) -> "Product":
        new = cls(
            name=data["name"],
            description=data["description"],
            price=float(data["price"]),
            stock=int(data["stock"]),
        )
        if products is not None:
            for p in products:
                if p.name == new.name:
                    p.stock += new.stock
                    p.price = new.price
                    return p
        return new


class Smartphone(Product):
    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        stock: int,
        efficiency: str,
        model: str,
        memory: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, stock)
        self.efficiency = efficiency
        self.model = model
        self.memory = memory
        self.color = color

    def __str__(self) -> str:
        return (
            f"{self.model} ({self.name}), "
            f"{self.price:.2f} руб. Остаток: {self.stock} шт."
        )


class LawnGrass(Product):
    def __init__(
        self,
        name: str,
        description: str,
        price: float,
        stock: int,
        country: str,
        germination_period: int,
        color: str,
    ) -> None:
        super().__init__(name, description, price, stock)
        self.country = country
        self.germination_period = germination_period
        self.color = color

    def __str__(self) -> str:
        return (
            f"{self.name} ({self.country}), "
            f"{self.price:.2f} руб. Остаток: {self.stock} шт."
        )


class ProductIterator:
    def __init__(self, category: "Category") -> None:
        self._products = list(category.products)
        self._index = 0

    def __iter__(self) -> "ProductIterator":
        return self

    def __next__(self) -> Product:
        if self._index >= len(self._products):
            raise StopIteration
        item = self._products[self._index]
        self._index += 1
        return item


class Category(BaseEntity):
    product_count: int = 0
    category_count: int = 0

    def __init__(
        self,
        name: str,
        description: str,
        products: Optional[List[Product]] = None,
    ) -> None:
        super().__init__(name, description)
        self.__products: List[Product] = products if products is not None else []
        Category.category_count += 1

    def add_product(self, product: Product) -> None:
        try:
            if not isinstance(product, Product):
                raise TypeError(
                    "В категорию можно добавлять только объекты класса "
                    "Product и его наследников"
                )
            if product.stock == 0:
                raise ZeroQuantityProductError()
        except ZeroQuantityProductError as e:
            print(f"Ошибка: {e}")
        else:
            self.__products.append(product)
            Category.product_count += 1
            print("Товар добавлен")
        finally:
            print("Обработка добавления товара завершена")

    @property
    def products(self) -> List[Product]:
        return list(self.__products)

    def average_price(self) -> float:
        """Средний ценник товаров в категории.

        Если в категории нет товаров, деление на ноль перехватывается,
        и метод возвращает 0.
        """
        total = sum(p.price for p in self.__products)
        try:
            return total / len(self.__products)
        except ZeroDivisionError:
            return 0

    def __str__(self) -> str:
        total_quantity = sum(p.stock for p in self.__products)
        return f"{self.name}, количество продуктов: {total_quantity} шт."

    @classmethod
    def new_product(cls, product_data: Dict[str, Any]) -> Product:
        return Product(
            name=product_data["name"],
            description=product_data["description"],
            price=product_data["price"],
            stock=product_data["stock"],
        )
