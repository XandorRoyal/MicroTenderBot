import logging

from discord import Client, Intents, Object, app_commands

from application import AppealService, AuthService
from discord_adapter import register_appeal_commands, register_auth_commands
from infrastructure import DiscordAppealRepository, RestClient, Settings


_LOG_FORMAT = "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
logging.basicConfig(level=logging.INFO, format=_LOG_FORMAT)
logger = logging.getLogger(__name__)


settings = Settings.from_env()

if settings.output_logging:
    _file_handler = logging.FileHandler(settings.output_logging, encoding="utf-8")
    _file_handler.setFormatter(logging.Formatter(_LOG_FORMAT))
    logging.getLogger().addHandler(_file_handler)
    logger.info("File logging enabled: %s", settings.output_logging)

intents = Intents.default()
intents.message_content = True

client = Client(intents=intents)
tree = app_commands.CommandTree(client)

appeal_repository = DiscordAppealRepository(
    client=client,
    guild_id=settings.guild_id,
    forum_channel_id=settings.forum_channel_id,
)
rest_client = RestClient(base_url=settings.backend_server_url)
appeal_service = AppealService(
    repository=appeal_repository,
    gateway=rest_client,
)
auth_service = AuthService(rest_client=rest_client)

register_auth_commands(
    tree=tree,
    guild_id=settings.guild_id,
    auth_service=auth_service,
    settings=settings,
)
register_appeal_commands(
    tree=tree,
    guild_id=settings.guild_id,
    appeal_service=appeal_service,
)
logger.info("Commands registered for guild_id=%s", settings.guild_id)


@client.event
async def on_ready() -> None:
    await tree.sync(guild=Object(id=settings.guild_id))
    logger.info("Bot is ready and command tree synced")


logger.info("Starting Discord client")
client.run(settings.discord_token)