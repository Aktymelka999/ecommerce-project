from abc import ABC, abstractmethod


class BaseEntity(ABC):
    """Абстрактный класс для общих сущностей: категория, заказ и т. д."""

    def __init__(self, name: str, description: str) -> None:
        self.name = name
        self.description = description

    @abstractmethod
    def __str__(self) -> str:
        pass
