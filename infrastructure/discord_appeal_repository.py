import re

from discord import Client, ForumChannel, Thread

from domain.appeal import AppealDraft, AppealThreadReference
from domain.exceptions import (
    AppealChannelNotFoundError,
    AppealIdRequiredError,
    AppealNotFoundError,
    InvalidAppealIdError,
)


class DiscordAppealRepository:
    def __init__(self, client: Client, guild_id: int, forum_channel_id: int) -> None:
        self.client = client
        self.guild_id = guild_id
        self.forum_channel_id = forum_channel_id

    async def create_appeal(self, id, draft: AppealDraft) -> AppealThreadReference:
        guild = self.client.get_guild(self.guild_id)
        forum_channel = guild.get_channel(self.forum_channel_id) if guild else None
        if not isinstance(forum_channel, ForumChannel):
            fetched_channel = await self.client.fetch_channel(self.forum_channel_id)
            if not isinstance(fetched_channel, ForumChannel):
                raise AppealChannelNotFoundError("Configured forum channel is not a forum")
            forum_channel = fetched_channel

        created = await forum_channel.create_thread(
            name=draft.title,
            content=f"**ID: {id}**\n**Amount:** ${draft.amount}\n**Description:** {draft.description}\n**Appealer:** <@{draft.appealer_id}>",
        )
        created_thread = created.thread if hasattr(created, "thread") else created
        return AppealThreadReference(id=created_thread.id, mention=created_thread.mention)

    async def resolve_current_appeal(
        self, current_channel_id: int | None
    ) -> tuple[int, AppealThreadReference]:
        if current_channel_id is None:
            raise AppealIdRequiredError("Run this command inside the appeal thread.")

        thread = await self._get_thread(current_channel_id)
        appeal_id = await self._get_appeal_id_from_thread(thread)
        return appeal_id, AppealThreadReference(id=thread.id, mention=thread.mention)

    async def close_appeal_thread(self, thread_id: int) -> None:
        thread = await self._get_thread(thread_id)
        await thread.edit(archived=True, locked=True)

    async def _get_forum_channel(self) -> ForumChannel:
        guild = self.client.get_guild(self.guild_id)
        forum_channel = guild.get_channel(self.forum_channel_id) if guild else None
        if isinstance(forum_channel, ForumChannel):
            return forum_channel

        fetched_channel = await self.client.fetch_channel(self.forum_channel_id)
        if not isinstance(fetched_channel, ForumChannel):
            raise AppealChannelNotFoundError("Configured forum channel is not a forum")

        return fetched_channel

    async def _get_thread(self, thread_id: int) -> Thread:
        guild = self.client.get_guild(self.guild_id)
        thread = guild.get_thread(thread_id) if guild else None
        if isinstance(thread, Thread):
            return thread

        try:
            fetched_channel = await self.client.fetch_channel(thread_id)
        except Exception as exc:
            raise AppealNotFoundError("I couldn't find that appeal thread.") from exc

        if not isinstance(fetched_channel, Thread):
            raise AppealNotFoundError("This command must be run inside an appeal thread.")

        return fetched_channel

    async def _get_appeal_id_from_thread(self, thread: Thread) -> int:
        try:
            starter_message = await thread.fetch_message(thread.id)
        except Exception as exc:
            raise AppealNotFoundError("I couldn't read the appeal thread starter message.") from exc

        match = re.search(r"\*\*ID:\s*(\d+)\*\*", starter_message.content)
        if match is None:
            raise InvalidAppealIdError("This appeal thread does not contain a valid appeal ID.")

        return int(match.group(1))
