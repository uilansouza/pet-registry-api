class UsernameAlreadyRegistered(Exception):
    def __init__(self) -> None:
        super().__init__("Username already registered")
