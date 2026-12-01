class ZeroQuantityProductError(ValueError):
    """Исключение: товар с нулевым количеством не может быть добавлен."""

    def __init__(self, message: str = "Товар с нулевым количеством не может быть добавлен") -> None:
        super().__init__(message)
