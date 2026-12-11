class OwnerNotFound(Exception):
    def __init__(self) -> None:
        super().__init__("Owner not found")
