from src.base_entity import BaseEntity
from src.custom_exceptions import ZeroQuantityProductError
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
        try:
            if not isinstance(product, Product):
                raise TypeError(
                    "В заказе может быть только объект класса Product "
                    "и его наследников"
                )
            if quantity <= 0:
                raise ZeroQuantityProductError()
        except ZeroQuantityProductError as e:
            print(f"Ошибка: {e}")
            raise
        else:
            print("Товар добавлен")
        finally:
            print("Обработка добавления товара завершена")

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
