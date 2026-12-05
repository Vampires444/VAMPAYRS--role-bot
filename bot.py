import discord, time, json, os, io, math, random
from discord.ext import commands, tasks
from discord.ui import View, Button, Modal, TextInput
from PIL import Image, ImageDraw, ImageFont, ImageOps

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

TOKEN = os.getenv("DISCORD_TOKEN_2")

def get_role(guild, name):
    return discord.utils.get(guild.roles, name=name)

def get_channel_by_name(guild, name):
    return discord.utils.get(guild.text_channels, name=name)

def find_channel(guild, word):
    for ch in guild.text_channels:
        if word in ch.name.lower():
            return ch
    return None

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
        embed.set_image(url=interaction.guild.icon.url if interaction.guild.icon else None)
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
    setup_embed.set_thumbnail(url=ctx.guild.icon.url if ctx.guild.icon else None)
    setup_embed.set_footer(text="LAS VENTURAS")
    setup_embed.timestamp = discord.utils.utcnow()

    await channel.send(embed=setup_embed, view=view)
    await ctx.send("تم ✅")

# ===== الترحيب بالأعضاء الجداد =====
@bot.event
async def on_member_join(member):
    print(f"دخل عضو جديد: {member}")

    channel = get_channel_by_name(member.guild, WELCOME_CHANNEL_NAME)
    if channel is None:
        print("ما لقيتش قناة welcome")
        return

    try:
        bg = Image.open(WELCOME_IMAGE).convert("RGBA")
    except FileNotFoundError:
        print(f"ما لقيتش التصويرة {WELCOME_IMAGE}")
        bg = Image.new("RGBA", (1000, 360), (15, 15, 20, 255))

    bg = ImageOps.fit(bg, (1000, 360))

    avatar_bytes = await member.display_avatar.replace(size=256).read()
    avatar = Image.open(io.BytesIO(avatar_bytes)).convert("RGBA")
    avatar = ImageOps.fit(avatar, (235, 235))

    mask = Image.new("L", (235, 235), 0)
    ImageDraw.Draw(mask).ellipse((0, 0, 235, 235), fill=255)
    avatar.putalpha(mask)

    try:
        font_title = ImageFont.truetype("DejaVuSans-Bold.ttf", 72)
        font_name = ImageFont.truetype("DejaVuSans-Bold.ttf", 40)
        font_small = ImageFont.truetype("DejaVuSans.ttf", 30)
    except:
        font_title = font_name = font_small = ImageFont.load_default()

    leaves = []
    for _ in range(45):
        leaves.append([
            random.randint(0, 1000),
            random.randint(-360, 360),
            random.randint(7, 14),
            random.uniform(2, 5),
            random.uniform(0, 6.28),
            random.choice([(230, 90, 25), (245, 140, 35), (200, 45, 35), (255, 180, 60)])
        ])

    frames = []

    for frame_no in range(30):
        frame = bg.copy()
        draw = ImageDraw.Draw(frame, "RGBA")

        # لوحة كحلة شفافة باش تغطي الكتابة القديمة
        draw.rounded_rectangle((35, 35, 720, 325), radius=35, fill=(0, 0, 0, 165))

        # الأفاتار على اليسار + دائرة حمراء
        frame.alpha_composite(avatar, (60, 62))
        draw = ImageDraw.Draw(frame, "RGBA")
        draw.ellipse((53, 55, 302, 304), outline=(235, 20, 45, 255), width=8)

        # الكتابة في الوسط
        draw.text((510, 105), "WELCOME", font=font_title,
                  fill=(255, 255, 255, 255), stroke_width=3,
                  stroke_fill=(220, 20, 45, 255), anchor="mm")
        draw.text((510, 185), member.name[:20].upper(), font=font_name,
                  fill=(255, 255, 255, 255), anchor="mm")
        draw.text((510, 240), f"Member #{member.guild.member_count}",
                  font=font_small, fill=(230, 230, 230, 255), anchor="mm")

        # الأوراق كيطيحوا
        for x, y, size, speed, phase, color in leaves:
            yy = (y + frame_no * speed) % 390 - 15
            xx = x + math.sin(frame_no / 4 + phase) * 18
            draw.polygon(
                [(xx, yy), (xx + size, yy + size // 2),
                 (xx, yy + size), (xx - size // 2, yy + size // 2)],
                fill=color + (235,)
            )

        frames.append(frame.convert("P", palette=Image.ADAPTIVE))

    output = io.BytesIO()
    frames[0].save(output, format="GIF", save_all=True,
                   append_images=frames[1:], duration=70, loop=0)
    output.seek(0)
    file = discord.File(output, filename="welcome.gif")

    rules = find_channel(member.guild, "rules")
    annonces = find_channel(member.guild, "announcement") or find_channel(member.guild, "annonce")
    discussion = find_channel(member.guild, "discussion") or find_channel(member.guild, "chat")

    rules_txt = rules.mention if rules else "#rules"
    annonces_txt = annonces.mention if annonces else "#announcements"
    discussion_txt = discussion.mention if discussion else "#discussion"

    embed = discord.Embed(
        title="🎉 WELCOME TO OUR COMMUNITY!",
        description=(
            f"Hey {member.mention}! We're happy to have you here.\n\n"
            "🔥 Join the community, meet new players and enjoy exclusive content.\n"
            "📜 Make sure to read the rules.\n"
            "💬 Introduce yourself and meet other members.\n"
            "💎 Discover our VIP benefits.\n"
            "🚀 This is just the beginning!\n\n"
            f"👤 You are officially our member **#{member.guild.member_count}**.\n\n"
            "Enjoy your stay and welcome to the family! ❤️\n\n"
            f"📜 **Règlement**\n{rules_txt}\n\n"
            f"📢 **Annonces**\n{annonces_txt}\n\n"
            f"💬 **Discussion**\n{discussion_txt}"
        ),
        color=0xFF0000
    )
    embed.set_author(name=member.display_name, icon_url=member.display_avatar.url)
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_image(url="attachment://welcome.gif")
    embed.set_footer(
        text=f"LAS VENTURAS • {member.guild.member_count} membres",
        icon_url=member.guild.icon.url if member.guild.icon else None
    )

    await channel.send(content=member.mention, embed=embed, file=file)
    print("تصيفط الترحيب")

@bot.command()
async def testwelcome(ctx):
    await ctx.send("كنجرّب الترحيب...")
    await on_member_join(ctx.author)

@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and len(after.channel.members) >= 2:
        if member.id not in voice_start:
            voice_start[member.id] = time.time()
    if before.channel and (not after.channel or len(before.channel.members) < 2):
        if member.id in voice_start:
            diff = time.time() - voice_start.pop(member.id)
            saved[member.id] = saved.get(member.id, 0) + diff
            save()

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

bot.run(TOKEN)
