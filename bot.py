import discord, time, json, os, io, math, random, asyncio
from discord.ext import commands, tasks
from discord.ui import View, Button, Modal, TextInput
from PIL import Image, ImageDraw, ImageFont, ImageOps
from aiohttp import web

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ===== غير بالسميات - بلا IDs =====
APPLY_CHANNEL_NAME = "⋆🛡️-𝑨𝒑𝒑𝒍𝒚-𝑺𝒕𝒂𝒇𝒇"
ACCEPT_CHANNEL_NAME = "╭・✦・𝑨𝑪𝑪𝑬𝑷𝑻-𝑺𝑻𝑨𝑭𝑭-・✦・╮"
WELCOME_CHANNEL_NAME = "welcome"
WELCOME_IMAGE = "IMG-20261205-WA1361.jpg"
ROLE_1_NAME = "⋆ 📋 Staff Manager"
ROLE_2_NAME = "2⋆ 📢 Manager"
ROLE_3_NAME = "3⋆ 🎨 Designer"
ROLE_4_NAME = "4⋆ ⚙️ Developer"

TOKEN = os.getenv("DISCORD_TOKEN_2") or os.getenv("TOKEN")

# ===== Game / Temp Roles =====
GAME_REQUIRED_SECONDS = 30 * 60
TEMP_REQUIRED_SECONDS = 5 * 60 * 60
PROGRESS_FILE = "temp_progress.json"

GAME_CHANNELS = {
    "⚽・ Pes": "⚽・ Pes",
    "☢️・Oxide": "☢️・Oxide",
    "🔥・ Free Fire": "🔥・ Free Fire",
    "ඞ  ・ among-us": "ඞ  ・ among-us",
    "• Valorant": "• Valorant",
    "・ Mafia 💀△": "・ Mafia 💀△",
    "🐺・wolfy": "🐺・wolfy",
    "🪐 • stumble-guys": "🪐 • stumble-guys",
    "😴・AFK Land": "😴・AFK Land",
    "🎮 • Roblox": "🎮 • Roblox",
}

TEMP_CHANNELS = {
    "🔊 🍷】 Solo Temp",
    "🔊 🍻】 Duo Temp",
    "🔊 🍾】 Trio Temp",
    "🔊 🍷】 Squad Temp",
}

TEMP_ROLE_NAME = "🍷 Temp Legend"

game_tasks = {}
temp_tasks = {}
temp_sessions = {}

def get_role(guild, name):
    return discord.utils.get(guild.roles, name=name)

def get_channel_by_name(guild, name):
    return discord.utils.get(guild.text_channels, name=name)

# ===== Staff hours =====
if os.path.exists("hours.json"):
    try:
        saved = json.load(open("hours.json"))
        saved = {int(k): v for k, v in saved.items()}
    except:
        saved = {}
else:
    saved = {}
voice_start = {}

def save():
    json.dump(saved, open("hours.json", "w"))

# ===== Temp progress =====
def load_progress():
    try:
        with open(PROGRESS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_progress():
    with open(PROGRESS_FILE, "w", encoding="utf-8") as file:
        json.dump(temp_progress, file)

temp_progress = load_progress()

def is_temp_channel(channel):
    if channel is None:
        return False
    return channel.name.strip() in TEMP_CHANNELS

async def give_role(member, role_name, reason):
    role = discord.utils.get(member.guild.roles, name=role_name)
    if role is None:
        role = await member.guild.create_role(name=role_name)
    if role not in member.roles:
        await member.add_roles(role, reason=reason)
        print(f"Role {role_name} given to {member}")

async def game_timer(member, channel_name, role_name):
    try:
        await asyncio.sleep(GAME_REQUIRED_SECONDS)
        if not member.voice or not member.voice.channel:
            return
        if member.voice.channel.name.strip() != channel_name:
            return
        await give_role(member, role_name, f"Stayed 30 minutes in {channel_name}")
    except asyncio.CancelledError:
        pass
    except discord.Forbidden:
        print("Missing permission: move the bot role above the game roles")
    finally:
        game_tasks.pop(member.id, None)

def cancel_game_timer(member_id):
    task = game_tasks.pop(member_id, None)
    if task:
        task.cancel()

def start_game_timer(member, channel):
    if member.bot or channel is None:
        return
    channel_name = channel.name.strip()
    role_name = GAME_CHANNELS.get(channel_name)
    if role_name is None:
        return
    cancel_game_timer(member.id)
    game_tasks[member.id] = asyncio.create_task(game_timer(member, channel_name, role_name))

async def temp_timer(member):
    try:
        while True:
            await asyncio.sleep(60)
            if member.id not in temp_sessions:
                return
            if not member.voice or not is_temp_channel(member.voice.channel):
                return
            saved_time = temp_progress.get(str(member.id), 0)
            session_time = time.time() - temp_sessions[member.id]
            if saved_time + session_time >= TEMP_REQUIRED_SECONDS:
                await give_role(member, TEMP_ROLE_NAME, "Collected 5 hours in Temp voice channels")
                return
    except asyncio.CancelledError:
        pass
    except discord.Forbidden:
        print("Missing permission: move the bot role above 🍷 Temp Legend")
    finally:
        temp_tasks.pop(member.id, None)

def start_temp_session(member):
    if member.bot or member.id in temp_sessions:
        return
    temp_sessions[member.id] = time.time()
    temp_tasks[member.id] = asyncio.create_task(temp_timer(member))

def end_temp_session(member_id):
    started_at = temp_sessions.pop(member_id, None)
    if started_at is not None:
        elapsed = int(time.time() - started_at)
        key = str(member_id)
        temp_progress[key] = temp_progress.get(key, 0) + elapsed
        save_progress()
    task = temp_tasks.pop(member_id, None)
    if task:
        task.cancel()

# ===== Web server for Render =====
async def health_check(request):
    return web.Response(text="Bot is running")

async def start_web_server():
    app = web.Application()
    app.router.add_get("/", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    port = int(os.getenv("PORT", "10000"))
    site = web.TCPSite(runner, "0.0.0.0", port)
    await site.start()

# ===== الاستمارة =====
class ApplyModal(Modal, title="🛡️ STAFF APPLICATION"):
    q1 = TextInput(label="What is your age? / Ch7al f 3omrek?")
    q2 = TextInput(label="Hours active daily? / Ch7al sa3a active?")
    q3 = TextInput(label="Previous staff experience?", style=discord.TextStyle.paragraph)
    q4 = TextInput(label="Why join us? / 3lach bghiti td5ol?", style=discord.TextStyle.paragraph)
    q5 = TextInput(label="Handle problem between members?", style=discord.TextStyle.paragraph)

    async def on_submit(self, interaction):
        channel = get_channel_by_name(interaction.guild, ACCEPT_CHANNEL_NAME)
        if channel is None:
            await interaction.response.send_message("ما لقيتش قناة ACCEPT ❌", ephemeral=True)
            return
        embed = discord.Embed(
            title="👑 LAS VENTURAS | طلب جديد",
            description="━━━━━━━━━━━━━━━━━━━━━━\n**🛡️ STAFF APPLICATION**\n━━━━━━━━━━━━━━━━━━━━━━",
            color=0xFF0000
        )
        embed.set_author(name=f"{interaction.user.display_name} - طلب ستاف", icon_url=interaction.user.display_avatar.url)
        embed.set_thumbnail(url=interaction.user.display_avatar.url)
        if interaction.guild.icon:
            embed.set_image(url=interaction.guild.icon.url)
        embed.add_field(name="👤 العضو", value=interaction.user.mention, inline=True)
        embed.add_field(name="🆔 ID", value=f"`{interaction.user.id}`", inline=True)
        embed.add_field(name="🎂 Age", value=f"```{self.q1.value}```", inline=True)
        embed.add_field(name="⏰ Hours Daily", value=f"```{self.q2.value}```", inline=True)
        embed.add_field(name="💼 Experience", value=f"```{self.q3.value}```", inline=False)
        embed.add_field(name="❓ Why Join?", value=f"```{self.q4.value}```", inline=False)
        embed.add_field(name="⚖️ Handle Problem", value=f"```{self.q5.value}```", inline=False)
        embed.set_footer(text="LAS VENTURAS", icon_url=interaction.guild.icon.url if interaction.guild.icon else None)
        embed.timestamp = discord.utils.utcnow()
        await channel.send(embed=embed, view=AdminView(interaction.user))
        await interaction.response.send_message("تم إرسال طلبك ✅ تسنى القبول فـ ACCEPT-STAFF", ephemeral=True)

class AdminView(View):
    def __init__(self, user):
        super().__init__(timeout=None)
        self.user = user

    @discord.ui.button(label="قبول ✅", style=discord.ButtonStyle.green)
    async def accept(self, interaction, button):
        member = interaction.guild.get_member(self.user.id)
        role = get_role(interaction.guild, ROLE_1_NAME)
        if member and role:
            await member.add_roles(role)
            done = discord.Embed(title="✅ تم القبول", description=f"{member.mention} تقبل كـ **{ROLE_1_NAME}**", color=0xFF0000)
            done.set_thumbnail(url=member.display_avatar.url)
            await interaction.response.send_message(embed=done)
        else:
            await interaction.response.send_message("ما لقيتش العضو ولا الرتبة ❌", ephemeral=True)
        self.stop()

    @discord.ui.button(label="رفض ❌", style=discord.ButtonStyle.red)
    async def reject(self, interaction, button):
        done = discord.Embed(title="❌ تم الرفض", description=f"{self.user.mention} ترفض", color=0xFF0000)
        done.set_thumbnail(url=self.user.display_avatar.url)
        await interaction.response.send_message(embed=done)
        self.stop()

@bot.command()
async def setup(ctx):
    view = View(timeout=None)
    b = Button(label="🛡️ Apply Staff", style=discord.ButtonStyle.danger)
    async def cb(interaction):
        await interaction.response.send_modal(ApplyModal())
    b.callback = cb
    view.add_item(b)
    channel = get_channel_by_name(ctx.guild, APPLY_CHANNEL_NAME)
    if channel is None:
        await ctx.send("ما لقيتش قناة APPLY ❌")
        return
    setup_embed = discord.Embed(
        title="👑 LAS VENTURAS",
        description="━━━━━━━━━━━━━━━━━━━━━━\n**🛡️ بغيتي تولي ستاف ؟**\n━━━━━━━━━━━━━━━━━━━━━━\n\n> **📋 المنصب:** Staff Manager\n> **⏰ الحالة:** التقديم مفتوح\n> **📌 الشروط:** +16 | أكتيف | تحترم القوانين\n\n**👇 ورك على الزر لتحت و عمر الاستمارة**",
        color=0xFF0000
    )
    setup_embed.set_author(name="LAS VENTURAS | STAFF APPLICATION", icon_url=ctx.guild.icon.url if ctx.guild.icon else None)
    if ctx.guild.icon:
        setup_embed.set_thumbnail(url=ctx.guild.icon.url)
    setup_embed.set_footer(text="LAS VENTURAS")
    setup_embed.timestamp = discord.utils.utcnow()
    setup_embed.set_image(url="https://media.tenor.com/j051rE7tQbsAAAAC/monkey-d-luffy-luffy.gif")
    await channel.send(embed=setup_embed, view=view)

# ===== الترحيب =====
@bot.event
async def on_member_join(member):
    channel = get_channel_by_name(member.guild, WELCOME_CHANNEL_NAME)
    if channel is None:
        return
    try:
        bg = Image.open(WELCOME_IMAGE).convert("RGBA")
    except FileNotFoundError:
        bg = Image.new("RGBA", (800, 288), (15, 15, 20, 255))
    bg = ImageOps.fit(bg, (800, 288))
    avatar_bytes = await member.display_avatar.replace(size=256).read()
    avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
    avatar = ImageOps.fit(avatar, (185, 185))
    mask = Image.new("L", (185, 185), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 185, 185), fill=255)
    avatar.putalpha(mask)
    leaves = [[random.randint(0, 800), random.randint(-288, 288), random.randint(7, 14),
               random.uniform(2, 5), random.uniform(0, 6.28),
               random.choice([(230,90,25),(245,140,35),(200,45,35),(255,180,60)])] for _ in range(45)]
    frames = []
    for frame_no in range(30):
        frame = bg.copy()
        frame.alpha_composite(avatar, (48, 50))
        draw = ImageDraw.Draw(frame, "RGBA")
        draw.ellipse((42, 44, 239, 241), outline=(235, 20, 45, 255), width=6)
        for x, y, size, speed, phase, color in leaves:
            yy = (y + frame_no * speed) % 315 - 15
            xx = x + math.sin(frame_no / 4 + phase) * 18
            draw.polygon([(xx, yy), (xx + size, yy + size // 2), (xx, yy + size), (xx - size // 2, yy + size // 2)], fill=color + (235,))
        frames.append(frame.convert("P", palette=Image.ADAPTIVE))
    output = io.BytesIO()
    frames[0].save(output, format="GIF", save_all=True, append_images=frames[1:], duration=70, loop=0)
    output.seek(0)
    file = discord.File(output, filename="welcome.gif")
    rules = get_channel_by_name(member.guild, "📌・𝒓𝒖𝒍𝒆𝒔")
    annonces = get_channel_by_name(member.guild, "📢・𝒂𝒏𝒏𝒐𝒖𝒏𝒄𝒆𝒎𝒆𝒏𝒕𝒔")
    discussion = get_channel_by_name(member.guild, "💬・𝐜𝐡𝐚𝐭")
    embed = discord.Embed(
        title="🎉 WELCOME TO OUR COMMUNITY!",
        description=(
            f"Hey {member.mention}! We're happy to have you here.\n\n"
            "🔥 Join the community, meet new players and enjoy exclusive content.\n"
            "📜 Make sure to read the rules.\n💬 Introduce yourself and meet other members.\n"
            "💎 Discover our VIP benefits.\n🚀 This is just the beginning!\n\n"
            f"👤 You are officially our member **#{member.guild.member_count}**.\n\n"
            "Enjoy your stay and welcome to the family! ❤️\n\n"
            f"📌・𝒓𝒖𝒍𝒆𝒔\n{rules.mention if rules else '📌・𝒓𝒖𝒍𝒆𝒔'}\n\n"
            f"📢・𝒂𝒏𝒏𝒐𝒖𝒏𝒄𝒆𝒎𝒆𝒏𝒕𝒔\n{annonces.mention if annonces else '📢・𝒂𝒏𝒏𝒐𝒖𝒏𝒄𝒆𝒎𝒆𝒏𝒕𝒔'}\n\n"
            f"💬・𝐜𝐡𝐚𝐭\n{discussion.mention if discussion else '💬・𝐜𝐡𝐚𝐭'}"
        ),
        color=0xFF0000
    )
    embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_image(url="attachment://welcome.gif")
    embed.set_footer(text=f"LAS VENTURAS • {member.guild.member_count} membres",
                     icon_url=member.guild.icon.url if member.guild.icon else None)
    await channel.send(content=member.mention, embed=embed, file=file)

@bot.command()
async def testwelcome(ctx):
    await ctx.send("كنجرّب الترحيب...")
    await on_member_join(ctx.author)

# ===== Voice: Staff hours + Game roles + Temp =====
@bot.event
async def on_voice_state_update(member, before, after):
    if member.bot:
        return
    if after.channel and len(after.channel.members) >= 2:
        if member.id not in voice_start:
            voice_start[member.id] = time.time()
    if before.channel and (not after.channel or len(before.channel.members) < 2):
        if member.id in voice_start:
            diff = time.time() - voice_start.pop(member.id)
            saved[member.id] = saved.get(member.id, 0) + diff
            save()
    before_name = before.channel.name.strip() if before.channel else None
    after_name = after.channel.name.strip() if after.channel else None
    if before_name != after_name:
        cancel_game_timer(member.id)
        start_game_timer(member, after.channel)
    before_temp = is_temp_channel(before.channel)
    after_temp = is_temp_channel(after.channel)
    if after_temp and not before_temp:
        start_temp_session(member)
    elif before_temp and not after_temp:
        end_temp_session(member.id)

@tasks.loop(minutes=1)
async def check_promote():
    for guild in bot.guilds:
        accept_ch = get_channel_by_name(guild, ACCEPT_CHANNEL_NAME)
        if accept_ch is None:
            continue
        for member_id, total_sec in list(saved.items()):
            member = guild.get_member(member_id)
            if not member:
                continue
            hours = total_sec / 3600
            roles = [r.name for r in member.roles]
            if ROLE_1_NAME in roles and hours >= 10:
                await member.remove_roles(get_role(guild, ROLE_1_NAME))
                await member.add_roles(get_role(guild, ROLE_2_NAME))
                await accept_ch.send(f"🎉 {member.mention} طلع لـ **{ROLE_2_NAME}** - كمل 10h")
            elif ROLE_2_NAME in roles and hours >= 30:
                await member.remove_roles(get_role(guild, ROLE_2_NAME))
                await member.add_roles(get_role(guild, ROLE_3_NAME))
                await accept_ch.send(f"🎉 {member.mention} طلع لـ **{ROLE_3_NAME}** - كمل 30h")
            elif ROLE_3_NAME in roles and hours >= 40:
                await member.remove_roles(get_role(guild, ROLE_3_NAME))
                await member.add_roles(get_role(guild, ROLE_4_NAME))
                await accept_ch.send(f"👑 {member.mention} طلع لـ **{ROLE_4_NAME}** - كمل 40h")

@bot.event
async def on_ready():
    print(f"خدام: {bot.user}")
    if not check_promote.is_running():
        check_promote.start()
    for guild in bot.guilds:
        for channel in guild.voice_channels:
            for member in channel.members:
                start_game_timer(member, channel)
                if is_temp_channel(channel):
                    start_temp_session(member)

async def main():
    if not TOKEN:
        raise RuntimeError("DISCORD_TOKEN_2 environment variable is missing")
    async with bot:
        await start_web_server()
        await bot.start(TOKEN)

asyncio.run(main())
