from typing import Protocol

from domain.appeal import AppealDraft, AppealThreadReference
from domain.exceptions import AppealIdRequiredError


class AppealRepository(Protocol):
    async def create_appeal(self, id, draft: AppealDraft) -> AppealThreadReference:
        ...

    async def resolve_current_appeal(
        self, current_channel_id: int | None
    ) -> tuple[int, AppealThreadReference]:
        ...

    async def close_appeal_thread(self, thread_id: int) -> None:
        ...


class AppealGateway(Protocol):
    async def create_appeal(
        self,
        appealer_id: str,
        title: str,
        amount: int,
        description: str,
    ) -> dict | None:
        ...

    async def close_appeal(self, appeal_id: int) -> dict | None:
        ...

    async def lend_to_appeal(
        self,
        appeal_id: int,
        pledger_id: int,
        amount: int,
    ) -> dict | None:
        ...

    async def activate_appeal(self, appeal_id: int) -> dict | None:
        ...

    async def repay_appeal(
        self,
        appeal_id: int,
        payer_id: int,
        amount: int,
    ) -> dict | None:
        ...


class AppealService:
    def __init__(
        self,
        repository: AppealRepository,
        gateway: AppealGateway,
    ) -> None:
        self.repository = repository
        self.gateway = gateway

    async def create(self, appealer_id: str, title: str, amount: int, description: str) -> AppealThreadReference:
        draft = AppealDraft(appealer_id=appealer_id, title=title, amount=amount, description=description)
        appeal = await self.gateway.create_appeal(
            appealer_id=draft.appealer_id,
            title=draft.title,
            amount=draft.amount,
            description=draft.description,
        )
        return await self.repository.create_appeal(appeal.get("id"), draft)

    async def close(self, current_channel_id: int | None) -> AppealThreadReference:
        if current_channel_id is None:
            raise AppealIdRequiredError("Run this command inside the appeal thread.")

        appeal_id, target_thread = await self.repository.resolve_current_appeal(
            current_channel_id=current_channel_id,
        )
        await self.gateway.close_appeal(appeal_id)
        return target_thread

    async def archive_thread(self, thread_id: int) -> None:
        await self.repository.close_appeal_thread(thread_id)

    async def lend(
        self,
        current_channel_id: int | None,
        pledger_id: int,
        amount: int,
    ) -> AppealThreadReference:
        if current_channel_id is None:
            raise AppealIdRequiredError("Run this command inside the appeal thread.")
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

        appeal_id, target_thread = await self.repository.resolve_current_appeal(
            current_channel_id=current_channel_id,
        )
        await self.gateway.lend_to_appeal(
            appeal_id=appeal_id,
            pledger_id=pledger_id,
            amount=amount,
        )
        return target_thread

    async def activate(self, current_channel_id: int | None) -> AppealThreadReference:
        if current_channel_id is None:
            raise AppealIdRequiredError("Run this command inside the appeal thread.")

        appeal_id, target_thread = await self.repository.resolve_current_appeal(
            current_channel_id=current_channel_id,
        )
        await self.gateway.activate_appeal(appeal_id)
        return target_thread

    async def repay(
        self,
        current_channel_id: int | None,
        payer_id: int,
        amount: int,
    ) -> AppealThreadReference:
        if current_channel_id is None:
            raise AppealIdRequiredError("Run this command inside the appeal thread.")
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

        appeal_id, target_thread = await self.repository.resolve_current_appeal(
            current_channel_id=current_channel_id,
        )
        await self.gateway.repay_appeal(
            appeal_id=appeal_id,
            payer_id=payer_id,
            amount=amount,
        )
        return target_thread
