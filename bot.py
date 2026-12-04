import discord, os, time
from discord.ext import commands, tasks
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)
ROLE_NAME = "VOICE KING"
voice_time = {}
@bot.event
async def on_ready():
    print(f"Bot khdam: {bot.user}")
    check_time.start()
@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and not before.channel:
        voice_time[member.id] = time.time()
    if before.channel and not after.channel:
        voice_time.pop(member.id, None)
@tasks.loop(seconds=30)
async def check_time():
    for guild in bot.guilds:
        role = discord.utils.get(guild.roles, name=ROLE_NAME)
        if not role: continue
        for member_id, start in list(voice_time.items()):
            member = guild.get_member(member_id)
            if not member: continue
            if time.time() - start >= 3600:
                if role not in member.roles:
                    await member.add_roles(role)
                    del voice_time[member_id]
bot.run(os.getenv("DISCORD_TOKEN"))
