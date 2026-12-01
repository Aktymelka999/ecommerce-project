class CreationMixin:
    """Миксин: при создании объекта печатает информацию
    о том, от какого класса и с какими параметрами он создан."""

    def __init__(self, *args, **kwargs):
        self._creation_repr = "{}({})".format(
            self.__class__.__name__,
            ", ".join(repr(arg) for arg in args),
        )
        print(self._creation_repr)
        super().__init__(*args, **kwargs)

    def __repr__(self) -> str:
        return self._creation_repr
