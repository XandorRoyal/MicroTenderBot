import logging

from infrastructure import RestClient


logger = logging.getLogger(__name__)


class AuthService:
    def __init__(self, rest_client: RestClient) -> None:
        self.rest_client = rest_client

    async def verify_minecraft(self, discord_id: int, mc_username: str) -> dict:
        username = mc_username.strip()
        if not username:
            raise ValueError("mc_username is required")

        logger.info("Verifying Minecraft link for discord_id=%s", discord_id)
        return await self.rest_client.verify_minecraft(discord_id, username)

    async def get_linked_mc_username(self, discord_id: int) -> str | None:
        logger.info("Fetching linked Minecraft username for discord_id=%s", discord_id)
        payload = await self.rest_client.get_linked_mc_username(discord_id)

        return payload

    async def unlink_minecraft(self, discord_id: int) -> None:
        logger.info("Unlinking Minecraft account for discord_id=%s", discord_id)
        await self.rest_client.unlink_minecraft(discord_id)

    async def get_account_id_from_discord(self, discord_id: int) -> str:
        logger.info("Fetching account id for discord_id=%s", discord_id)
        payload = await self.rest_client.get_id_from_discord(discord_id)

        if isinstance(payload, (int, str)):
            account_id = str(payload).strip()
            if not account_id:
                raise ValueError("Backend returned an empty account ID")
            return account_id

        if isinstance(payload, dict):
            raw_account_id = payload.get("account_id")
            if raw_account_id is None:
                raw_account_id = payload.get("id")

            if raw_account_id is None:
                raise ValueError("Backend response did not include an account ID")

            account_id = str(raw_account_id).strip()
            if not account_id:
                raise ValueError("Backend returned an empty account ID")
            return account_id

        raise ValueError("Unexpected backend response while resolving account ID")

    async def get_balance(self, discord_id: int) -> str:
        logger.info("Fetching balance for discord_id=%s", discord_id)
        payload = await self.rest_client.get_balance(discord_id)

        if isinstance(payload, (int, float, str)):
            balance = str(payload).strip()
            if not balance:
                raise ValueError("Backend returned an empty balance")
            return balance

        if isinstance(payload, dict):
            raw_balance = payload.get("balance")
            if raw_balance is None:
                raw_balance = payload.get("amount")

            if raw_balance is None:
                raise ValueError("Backend response did not include a balance")

            balance = str(raw_balance).strip()
            if not balance:
                raise ValueError("Backend returned an empty balance")
            return balance

        raise ValueError("Unexpected backend response while fetching balance")

    async def add_balance(self, discord_id: int, amount: int) -> str:
        if amount <= 0:
            raise ValueError("amount must be greater than 0")

        logger.info("Adding balance for discord_id=%s amount=%s", discord_id, amount)
        await self.rest_client.add_balance(discord_id, amount)

        return await self.get_balance(discord_id)
