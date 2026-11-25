class Organization:
    def __init__(self, id: int, name: str, description: str, contact_email: str):
        self.id = id
        self.name = name
        self.description = description
        self.contact_email = contact_email

    @property
    def info(self) -> str:
        return f"{self.name} ({self.contact_email})"

    def __str__(self):
        return self.name
