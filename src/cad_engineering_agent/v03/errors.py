class ContractError(ValueError):
    """A stable diagnostic code, location and human-readable detail."""

    def __init__(self, code: str, path: str, detail: str):
        self.code = code
        self.path = path
        self.detail = detail
        super().__init__(f"{code} {path}: {detail}")
