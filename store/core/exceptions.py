
class BaseException(Exception):
    message: str = "Internal Server Error"

    def __init__(self, message: str | None = None) -> None:
        if message:
            self.message = message


class NotFoundException(BaseException):
    message = "Not Found"


# Nova exceção para erro de inserção
class InsertError(BaseException):
    message = "Erro ao inserir o registro."
