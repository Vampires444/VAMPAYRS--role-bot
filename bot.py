import discord, time, json, os
from discord.ext import commands, tasks
from discord.ui import View, Button, Modal, TextInput

intents = discord.Intents.default()
intents.members = True
intents.message_content = True
intents.voice_states = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ===== غير بالسميات - بلا IDs =====
APPLY_CHANNEL_NAME = "⋆🛡️-𝑨𝒑𝒑𝒍𝒚-𝑺𝒕𝒂𝒇𝒇"
ACCEPT_CHANNEL_NAME = "╭・✦・𝑨𝑪𝑪𝑬𝑷𝑻-𝑺𝑻𝑨𝑭𝑭-・✦・╮"
ROLE_1_NAME = "1⋆ 📋 Staff Manager"
ROLE_2_NAME = "2⋆ 📢 Manager"
ROLE_3_NAME = "3⋆ 🎨 Designer"
ROLE_4_NAME = "4⋆ ⚙️ Developer"

# هادي هي اللي تزادت - كتجيب التوكن من Railway
TOKEN = os.getenv("DISCORD_TOKEN_2")

# ===== وظائف باش نجيبو الرتبة و القناة بالسمية =====
def get_role(guild, name):
    return discord.utils.get(guild.roles, name=name)

def get_channel_by_name(guild, name):
    return discord.utils.get(guild.text_channels, name=name)

# ===== حفظ الساعات =====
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
        embed = discord.Embed(title="👑 LAS VENTURAS - طلب جديد", color=0xFFD700)
        embed.add_field(name="الشخص", value=interaction.user.mention, inline=False)
        embed.add_field(name="1. Age", value=self.q1.value, inline=False)
        embed.add_field(name="2. Hours daily", value=self.q2.value, inline=False)
        embed.add_field(name="3. Experience", value=self.q3.value, inline=False)
        embed.add_field(name="4. Why join?", value=self.q4.value, inline=False)
        embed.add_field(name="5. Handle problem", value=self.q5.value, inline=False)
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
            await interaction.response.send_message(f"تم قبول {member.mention} كـ {ROLE_1_NAME} ✅")
        else:
            await interaction.response.send_message("ما لقيتش العضو ولا الرتبة ❌", ephemeral=True)
        self.stop()
    @discord.ui.button(label="رفض ❌", style=discord.ButtonStyle.red)
    async def reject(self, interaction, button):
        await interaction.response.send_message(f"تم رفض {self.user.mention}")
        self.stop()

@bot.command()
async def setup(ctx):
    view = View(timeout=None)
    b = Button(label="🛡️ Apply Staff", style=discord.ButtonStyle.blurple)
    async def cb(interaction):
        await interaction.response.send_modal(ApplyModal())
    b.callback = cb
    view.add_item(b)
    channel = get_channel_by_name(ctx.guild, APPLY_CHANNEL_NAME)
    if channel is None:
        await ctx.send("ما لقيتش قناة APPLY ❌")
        return
    await channel.send("👑 **LAS VENTURAS**\nبغيتي تولي ستاف؟ ورك هنا و عمر الاستمارة:", view=view)
    await ctx.send("تم ✅")

# ===== حساب ساعات الفويس =====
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
            if not member: continue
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
    check_promote.start()

bot.run(TOKEN)
