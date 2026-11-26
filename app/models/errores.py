class ErrorOperacion(Exception):
    def __init__(self, clave: str) -> None:
        self.clave = clave
        super().__init__(clave)
