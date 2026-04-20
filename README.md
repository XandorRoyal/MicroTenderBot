# TenderBot

A Discord bot which acts like a frontend to the MicroTender Application. MicroTender is a peer small-cap lending service which can be used to connect borrowers and lenders.

NOTE: TenderBot does not allow more than one discord server per instance. This will be changed later as MicroTender will take a proactive role in cacheing instances of threads and updating thread instances globally.
add_balance has been added to test as well as no lending restrictions due to testing. add_balance is unprotected.

TenderBot can be set up by using the provided build tools: Makefile & Docker. 
## Environment Variables

Certain environmental variables need to be set in a .env file or otherwise set on the machine.

`DISCORD_TOKEN`         : Discord bot token.

`GUILD_ID`              : Guild id of the targetted guild.

`FORUM_CHANNEL_ID`      : Channel ID where forums are put.

`BACKEND_SERVER_URL`    : Server URL for MicroTender.

`VERIFICATION_LOCATION` : A string verification location to render to the user.