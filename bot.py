import discord, os, time
from discord.ext import commands, tasks
from discord import app_commands

intents = discord.Intents.all()
bot = commands.Bot(command_prefix="!", intents=intents)

ROLE_NAME = "VOICE KING"
voice_time = {}
# باش نحفظو الوقت حتى إلا خرج
saved_time = {}

@bot.event
async def on_ready():
    print(f"Bot khdam: {bot.user}")
    # إلا كان شي واحد دخل للفوكال قبل ما يخدم البوت
    for guild in bot.guilds:
        for vc in guild.voice_channels:
            for member in vc.members:
                if member.bot:
                    continue
                if member.id not in voice_time:
                    voice_time[member.id] = time.time()
    try:
        synced = await bot.tree.sync()
        print(f"Synced {len(synced)} commands")
    except Exception as e:
        print(e)
    check_time.start()

@bot.event
async def on_voice_state_update(member, before, after):
    if member.bot:
        return
    # دخل للفوكال
    if after.channel and not before.channel:
        # إلا كان خرج و رجع، كنكملو من فين وقف
        if member.id in saved_time:
            voice_time[member.id] = time.time() - saved_time[member.id]
            del saved_time[member.id]
        else:
            voice_time[member.id] = time.time()
    # خرج من الفوكال
    if before.channel and not after.channel:
        if member.id in voice_time:
            # كنحفظو شحال دوز
            saved_time[member.id] = time.time() - voice_time[member.id]
            del voice_time[member.id]

@tasks.loop(seconds=30)
async def check_time():
    for guild in bot.guilds:
        role = discord.utils.get(guild.roles, name=ROLE_NAME)
        if not role:
            continue
        for member_id, start in list(voice_time.items()):
            member = guild.get_member(member_id)
            if not member:
                continue
            if role in member.roles:
                del voice_time[member_id]
                continue
            if time.time() - start >= 3600:
                try:
                    await member.add_roles(role)
                    print(f"Zedna {ROLE_NAME} l {member.name}")
                    # ميساج فالخاص
                    try:
                        await member.send(f"👑 مبروك! وصلتي لساعة فالفوكال و خديتي رول **{ROLE_NAME}**")
                    except:
                        pass
                    del voice_time[member_id]
                    if member_id in saved_time:
                        del saved_time[member_id]
                except Exception as e:
                    print(f"Error: {e}")

@bot.tree.command(name="time", description="شوف شحال بقى ليك باش تاخد VOICE KING")
async def time_cmd(interaction: discord.Interaction):
    member = interaction.user
    role = discord.utils.get(interaction.guild.roles, name=ROLE_NAME)
    if role and role in member.roles:
        await interaction.response.send_message("👑 نتا دابا عندك **VOICE KING**!", ephemeral=True)
        return

    total = 0
    if member.id in voice_time:
        total = time.time() - voice_time[member.id]
    elif member.id in saved_time:
        total = saved_time[member.id]

    if total == 0:
        await interaction.response.send_message("❌ نتا ماشي فالفوكال دابا، دخل للفوكال باش يبدا يحسب ليك", ephemeral=True)
        return

    remaining = int(3600 - total)
    mins = remaining // 60
    secs = remaining % 60
    await interaction.response.send_message(f"⏳ بقى ليك **{mins} دقيقة و {secs} ثانية** باش تاخد **{ROLE_NAME}**", ephemeral=True)

bot.run(os.getenv("DISCORD_TOKEN"))
