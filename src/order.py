

from src.base_entity import BaseEntity
from src.models import Product


class Order(BaseEntity):
    """Заказ: ровно один товар, количество и итоговая стоимость."""

    def __init__(
        self,
        name: str,
        description: str,
        product: Product,
        quantity: int,
    ) -> None:
        if not isinstance(product, Product):
            raise TypeError(
                "В заказе может быть только объект класса Product "
                "и его наследников"
            )
        if quantity <= 0:
            raise ValueError("Количество товара должно быть больше нуля")

        super().__init__(name, description)
        self.product = product
        self.quantity = quantity

    @property
    def total_cost(self) -> float:
        return self.product.price * self.quantity

    def __str__(self) -> str:
        return (
            f"Заказ '{self.name}': {self.product.name}, "
            f"{self.quantity} шт., итоговая стоимость: "
            f"{self.total_cost:.2f} руб."
        )
