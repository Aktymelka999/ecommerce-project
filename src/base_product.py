from abc import ABC, abstractmethod


class BaseProduct(ABC):
    """Абстрактный базовый класс для всех продуктов."""

    name: str
    description: str
    stock: int

    @abstractmethod
    def __init__(self, name, description, price, stock):
        pass

    @abstractmethod
    def __str__(self):
        pass

    @abstractmethod
    def __add__(self, other):
        pass

    @property
    def price(self) -> float:
        return self._price

    @price.setter
    def price(self, value) -> None:
        if value <= 0:
            print("Цена не должна быть нулевая или отрицательная")
            return
        self._price = value
