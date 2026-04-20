from dataclasses import dataclass


@dataclass(frozen=True)
class AppealDraft:
    appealer_id: str
    title: str
    amount: int
    description: str

    def __post_init__(self) -> None:
        if not self.appealer_id.strip():
            raise ValueError("appealer_id must not be empty")
        if not self.title.strip():
            raise ValueError("title must not be empty")
        if self.amount <= 0:
            raise ValueError("amount must be greater than 0")
        if not self.description.strip():
            raise ValueError("description must not be empty")


@dataclass(frozen=True)
class AppealThreadReference:
    id: int
    mention: str
