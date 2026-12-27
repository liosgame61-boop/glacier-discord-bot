import os
from collections import defaultdict, deque

import aiohttp
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

GLACIER_COLOR = 0x00E5FF
WEBSITE_URL = "https://legendary-cascaron-0e5d24.netlify.app/"
WELCOME_CHANNEL_ID = os.getenv("WELCOME_CHANNEL_ID", "").strip()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "").strip()
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash").strip()

# Keeps a short per-user chat history for natural follow-up replies
USER_HISTORY: dict[int, deque[dict[str, str]]] = defaultdict(lambda: deque(maxlen=6))

SYSTEM_PROMPT = f"""You are Glacier Bot, the friendly, helpful assistant for the Glacier AntiCheat Discord server.
Keep replies concise (2-5 sentences), warm, and practical. Reply in the same language as the player (English or Hinglish).

Verified Glacier AntiCheat v3.1.0 facts:
- Website: {WEBSITE_URL}
- Supported servers: Paper, Purpur, Spigot, and Folia (Minecraft 1.20 to 1.21.4, Java 17/21, zero external dependencies).
- Editions:
  1. Frost (Free): 10 core checks, Auto-Kick on Max VL or Total VL 25, TPS lag-guard, /glacier autokick on|off|status, no license key needed.
  2. Blizzard (Paid): 20 checks (including AimBot V2 AimAssist A), Auto-Kick + repeat-kick BanWave escalation, Discord webhook alerts, BungeeCord proxy alerts, upgraded /glacier gui.
  3. Glacier Enterprise: 36 checks, Ghost-Client detection (Auto-Kick on Max VL / Total VL 22 / Ghost Confidence >= 85%), Developer API, Forensic JSONL logger, /glacier watch HUD, Prometheus/Grafana /metrics exporter.
- Installation: Upload only the .jar file from the ZIP into your server's plugins/ folder and restart the server (config.yml inside the ZIP is a reference copy).

If a player asks about purchasing, custom licensing, or server-specific staff issues, tell them to check the website or reach out to server staff. Never invent prices, commands, or features not listed above."""


def build_welcome_embed(member: discord.Member) -> discord.Embed:
    embed = discord.Embed(
        title="❄️ Welcome to Glacier AntiCheat!",
        description=(
            f"Hey {member.mention}, glad you're here! I'm **Glacier Bot** — "
            "your server assistant.\n\n"
            "Tap any button below to get started, or **reply to me / mention me** "
            "anytime if you need help with setup, editions, or commands."
        ),
        color=GLACIER_COLOR,
    )
    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(
        name="🚀 Quick Start",
        value=(
            f"• **Website:** {WEBSITE_URL}\n"
            "• **Free Edition:** Download **Frost (Free)** with 10 core checks\n"
            "• **Need Help?** Just say hi to me or type `!ask <your question>`"
        ),
        inline=False,
    )
    embed.set_footer(text=f"Member #{member.guild.member_count} • Glacier Protocol")
    return embed


class WelcomeHelpView(discord.ui.View):
    def __init__(self) -> None:
        super().__init__(timeout=None)

    @discord.ui.button(
        label="Download Frost (Free)",
        style=discord.ButtonStyle.primary,
        emoji="❄️",
        custom_id="glacier_welcome_frost",
    )
    async def frost_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        embed = discord.Embed(
            title="❄️ Download Glacier Frost (Free)",
            description=(
                f"Get **GlacierAC Frost (Free)** from the official site:\n{WEBSITE_URL}\n\n"
                "**3-Step Install:**\n"
                "1. Download the Frost ZIP and extract it.\n"
                "2. Upload **only the `.jar` file** into your server's `plugins/` folder.\n"
                "3. Restart your server (supports Paper, Purpur, Spigot, Folia `1.20–1.21.4` on Java 17/21)."
            ),
            color=GLACIER_COLOR,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(
        label="Compare Editions",
        style=discord.ButtonStyle.secondary,
        emoji="⚡",
        custom_id="glacier_welcome_editions",
    )
    async def editions_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        embed = discord.Embed(
            title="⚡ Glacier AntiCheat v3.1.0 Editions",
            description=f"Full details & downloads: {WEBSITE_URL}",
            color=GLACIER_COLOR,
        )
        embed.add_field(
            name="❄️ Frost (Free)",
            value="10 core checks, Auto-Kick (Max VL / Total VL 25), TPS lag-guard, no license key.",
            inline=False,
        )
        embed.add_field(
            name="🌨️ Blizzard (Paid)",
            value="20 checks (incl. AimBot V2), Auto-Kick + BanWave escalation, Discord & BungeeCord alerts, `/glacier gui`.",
            inline=False,
        )
        embed.add_field(
            name="🧊 Glacier Enterprise",
            value="36 checks, Ghost-Client detection, Developer API, Forensic JSONL logs, `/glacier watch` HUD, Prometheus `/metrics`.",
            inline=False,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(
        label="Setup & Commands",
        style=discord.ButtonStyle.secondary,
        emoji="🛠️",
        custom_id="glacier_welcome_setup",
    )
    async def setup_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        embed = discord.Embed(
            title="🛠️ Setup & Useful Commands",
            description=(
                "**In-Game Plugin Commands:**\n"
                "• `/glacier autokick on|off|status` — Toggle Auto-Kick\n"
                "• `/glacier gui` — Live control panel *(Blizzard & Enterprise)*\n"
                "• `/glacier watch` — Real-time watcher HUD *(Enterprise)*\n\n"
                "**Discord Bot Commands:**\n"
                "• `!glacier` — Editions & website link\n"
                "• `!ask <question>` — Ask me anything\n"
                "• `!ping` — Check bot latency"
            ),
            color=GLACIER_COLOR,
        )
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @discord.ui.button(
        label="Talk to Glacier",
        style=discord.ButtonStyle.success,
        emoji="💬",
        custom_id="glacier_welcome_chat",
    )
    async def chat_button(
        self, interaction: discord.Interaction, button: discord.ui.Button
    ) -> None:
        await interaction.response.send_message(
            "Hey! I'm always here to help 👋\n"
            "You can talk to me in 3 easy ways:\n"
            "1. **Mention me** in any channel (e.g., `@Glacier how do I install Frost?`)\n"
            "2. **Reply** directly to any of my messages\n"
            "3. **Send me a DM** or type `!ask <your question>`",
            ephemeral=True,
        )


def rule_based_reply(user_name: str, text: str) -> tuple[str, bool]:
    """Returns (reply_text, attach_help_buttons)."""
    q = text.lower().strip()

    if not q or any(w in q.split() for w in ("hi", "hello", "hey", "yo", "hii", "hlo", "namaste", "sup")):
        return (
            f"Hey **{user_name}**! 👋 Welcome to Glacier. "
            "Ask me anything about downloading **Frost (Free)**, comparing editions, "
            "installing on your Minecraft server, or using `/glacier` commands!",
            True,
        )

    if any(k in q for k in ("thank", "thx", "ty", "shukriya", "tysm")):
        return (
            f"Anytime, **{user_name}**! ❄️ Just mention me or reply here whenever you need help again.",
            False,
        )

    if any(k in q for k in ("bye", "goodbye", "cya", "see ya")):
        return (
            f"See you around, **{user_name}**! Have a great time on the server. ❄️",
            False,
        )

    if any(k in q for k in ("download", "link", "website", "site", "get frost", "free")):
        return (
            f"You can download **GlacierAC Frost (Free)** and view all editions right here:\n{WEBSITE_URL}\n\n"
            "Just extract the ZIP, drop **only the `.jar`** into your `plugins/` folder, and restart your server!",
            False,
        )

    if any(k in q for k in ("install", "setup", "how to", "jar", "plugin", "version", "paper", "purpur", "spigot", "folia", "java")):
        return (
            "**How to install GlacierAC v3.1.0:**\n"
            "1. Make sure your server runs **Paper, Purpur, Spigot, or Folia (1.20–1.21.4)** on **Java 17 or 21**.\n"
            "2. Upload **only the `.jar` file** from the ZIP into your `plugins/` folder (the `config.yml` in the ZIP is just a reference copy).\n"
            "3. Restart your server — no extra dependency plugins are needed!\n\n"
            "Stuck on a specific step? Tell me what error you see and I'll help.",
            False,
        )

    if any(k in q for k in ("edition", "tier", "compare", "blizzard", "enterprise", "price", "cost", "paid", "buy", "upgrade")):
        return (
            "**GlacierAC v3.1.0 Editions:**\n"
            "• **Frost (Free):** 10 core checks, Auto-Kick, TPS lag-guard, no license key.\n"
            "• **Blizzard (Paid):** 20 checks (with AimBot V2), BanWave escalation, Discord/BungeeCord alerts, `/glacier gui`.\n"
            "• **Glacier Enterprise:** 36 checks, Ghost-Client detection, Developer API, Forensic JSONL logs, `/glacier watch`, Prometheus `/metrics`.\n\n"
            f"Check full details or grab an edition at {WEBSITE_URL} (or message server staff for purchase help).",
            False,
        )

    if any(k in q for k in ("autokick", "auto-kick", "command", "gui", "watch", "banwave", "kick", "vl")):
        return (
            "**Key GlacierAC Commands:**\n"
            "• `/glacier autokick on|off|status` — Control Auto-Kick (all editions)\n"
            "• `/glacier gui` — Live GUI with Auto-Kick toggle & BanWave runner *(Blizzard & Enterprise)*\n"
            "• `/glacier watch` — Real-time player watcher HUD *(Enterprise)*\n\n"
            "Auto-Kick triggers automatically on Max VL or Total VL (25 on Frost/Blizzard, 22 or Ghost Confidence ≥ 85% on Enterprise).",
            False,
        )

    if any(k in q for k in ("lag", "tps", "false", "flag", "bug", "error", "crash", "not working", "bypass")):
        return (
            f"Sorry you're running into trouble, **{user_name}**! A few quick checks:\n"
            "• Confirm your server is on **Minecraft 1.20–1.21.4** with **Java 17 or 21**.\n"
            "• Make sure only the `.jar` file is in `plugins/` (no duplicate older versions).\n"
            "• Glacier has a built-in **TPS lag-guard** to prevent false flags during server lag.\n\n"
            "Share the console error or check name here and I'll help narrow it down (or tag server staff for a bug report).",
            False,
        )

    if any(k in q for k in ("staff", "admin", "owner", "ticket", "support", "help")):
        return (
            f"I'm right here to help, **{user_name}**! Use the buttons below for quick guides, "
            "or tell me specifically what you need (install help, editions, commands, or troubleshooting). "
            "For account or purchase issues, please reach out to server staff.",
            True,
        )

    return (
        f"Got it, **{user_name}**! I can help with **GlacierAC downloads**, **editions (Frost / Blizzard / Enterprise)**, "
        "**server installation**, and **commands**. Tap a button below or ask a specific question!",
        True,
    )


async def generate_ai_reply(user_id: int, user_name: str, text: str) -> tuple[str, bool]:
    """Uses Gemini API if GEMINI_API_KEY is configured; otherwise uses built-in helper."""
    if not GEMINI_API_KEY:
        return rule_based_reply(user_name, text)

    history = USER_HISTORY[user_id]
    contents = [
        {"role": item["role"], "parts": [{"text": item["text"]}]}
        for item in history
    ]
    contents.append({"role": "user", "parts": [{"text": f"{user_name}: {text}"}]})

    url = (
        f"https://generativelanguage.googleapis.com/v1beta/models/"
        f"{GEMINI_MODEL}:generateContent?key={GEMINI_API_KEY}"
    )
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.6, "maxOutputTokens": 350},
    }

    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=15)) as session:
            async with session.post(url, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    parts = (
                        data.get("candidates", [{}])[0]
                        .get("content", {})
                        .get("parts", [])
                    )
                    reply = "".join(p.get("text", "") for p in parts).strip()
                    if reply:
                        history.append({"role": "user", "text": f"{user_name}: {text}"})
                        history.append({"role": "model", "text": reply})
                        return reply[:1900], False
    except Exception as exc:
        print(f"[AI Fallback] Gemini request failed: {exc}")

    return rule_based_reply(user_name, text)


def find_welcome_channel(guild: discord.Guild) -> discord.TextChannel | None:
    bot_member = guild.me

    if WELCOME_CHANNEL_ID.isdigit():
        ch = guild.get_channel(int(WELCOME_CHANNEL_ID))
        if isinstance(ch, discord.TextChannel) and bot_member and ch.permissions_for(bot_member).send_messages:
            return ch

    for ch in guild.text_channels:
        if "welcome" in ch.name.lower():
            if bot_member and ch.permissions_for(bot_member).send_messages:
                return ch

    if guild.system_channel and bot_member and guild.system_channel.permissions_for(bot_member).send_messages:
        return guild.system_channel

    return None


class GlacierBot(commands.Bot):
    def __init__(self) -> None:
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        super().__init__(command_prefix="!", intents=intents, help_command=None)

    async def setup_hook(self) -> None:
        # Register persistent buttons so they keep working after restarts
        self.add_view(WelcomeHelpView())


bot = GlacierBot()


@bot.event
async def on_ready() -> None:
    await bot.change_presence(
        activity=discord.Activity(type=discord.ActivityType.watching, name="Glacier Server")
    )
    mode = "Gemini AI + Built-in Helper" if GEMINI_API_KEY else "Built-in Helper"
    print(f"Online as {bot.user} | Chat Mode: {mode}")


@bot.event
async def on_member_join(member: discord.Member) -> None:
    channel = find_welcome_channel(member.guild)
    if channel:
        await channel.send(
            content=f"👋 Welcome {member.mention}!",
            embed=build_welcome_embed(member),
            view=WelcomeHelpView(),
        )

    # Send a friendly welcome DM if the player's DMs are open
    try:
        dm_embed = discord.Embed(
            title=f"❄️ Welcome to {member.guild.name}!",
            description=(
                f"Hey **{member.display_name}**! Thanks for joining.\n\n"
                "I'm **Glacier Bot** — you can reply right here in DM anytime to ask about "
                "downloading **Frost (Free)**, server setup, editions, or commands!"
            ),
            color=GLACIER_COLOR,
        )
        await member.send(embed=dm_embed, view=WelcomeHelpView())
    except (discord.Forbidden, discord.HTTPException):
        pass


@bot.event
async def on_message(message: discord.Message) -> None:
    if message.author.bot:
        return

    # Always let prefix commands (!ping, !glacier, !ask, etc.) run normally
    ctx = await bot.get_context(message)
    if ctx.valid:
        await bot.process_commands(message)
        return

    is_dm = isinstance(message.channel, discord.DMChannel)
    is_mentioned = (
        bot.user is not None
        and bot.user in message.mentions
        and not message.mention_everyone
    )
    is_reply_to_bot = False
    if message.reference and message.reference.message_id:
        ref_msg = message.reference.resolved
        if isinstance(ref_msg, discord.Message) and bot.user and ref_msg.author.id == bot.user.id:
            is_reply_to_bot = True

    if is_dm or is_mentioned or is_reply_to_bot:
        cleaned = message.content
        if bot.user:
            cleaned = cleaned.replace(f"<@{bot.user.id}>", "").replace(f"<@!{bot.user.id}>", "").strip()

        async with message.channel.typing():
            reply_text, show_buttons = await generate_ai_reply(
                message.author.id, message.author.display_name, cleaned
            )

        view = WelcomeHelpView() if show_buttons else None
        if is_dm:
            await message.channel.send(reply_text, view=view)
        else:
            await message.reply(reply_text, view=view, mention_author=False)


@bot.command()
async def ping(ctx: commands.Context) -> None:
    await ctx.send(f"Pong! `{round(bot.latency * 1000)}ms`")


@bot.command()
async def glacier(ctx: commands.Context) -> None:
    embed = discord.Embed(
        title="❄️ Glacier AntiCheat",
        description="Official editions: **Frost (Free)**, **Blizzard**, and **Glacier Enterprise**.",
        color=GLACIER_COLOR,
    )
    embed.add_field(name="Website", value=WEBSITE_URL, inline=False)
    await ctx.send(embed=embed, view=WelcomeHelpView())


@bot.command()
async def help(ctx: commands.Context) -> None:
    embed = discord.Embed(
        title="❄️ Glacier Bot Help",
        description=(
            "Tap a button below or talk to me by **mentioning me**, **replying to me**, "
            "**DMing me**, or using `!ask <question>`."
        ),
        color=GLACIER_COLOR,
    )
    embed.add_field(
        name="Commands",
        value=(
            "`!glacier` — Editions & website\n"
            "`!ask <question>` — Ask Glacier Bot anything\n"
            "`!ping` — Bot latency\n"
            "`!testwelcome` — Preview welcome message *(Manage Server)*\n"
            "`!clear <amount>` — Delete messages *(Manage Messages)*"
        ),
        inline=False,
    )
    await ctx.send(embed=embed, view=WelcomeHelpView())


@bot.command()
async def ask(ctx: commands.Context, *, question: str = "") -> None:
    async with ctx.typing():
        reply_text, show_buttons = await generate_ai_reply(
            ctx.author.id, ctx.author.display_name, question
        )
    view = WelcomeHelpView() if show_buttons else None
    await ctx.reply(reply_text, view=view, mention_author=False)


@bot.command()
@commands.has_permissions(manage_guild=True)
async def testwelcome(ctx: commands.Context) -> None:
    if isinstance(ctx.author, discord.Member):
        await ctx.send(
            content=f"👋 Welcome {ctx.author.mention}! *(Preview)*",
            embed=build_welcome_embed(ctx.author),
            view=WelcomeHelpView(),
        )


@testwelcome.error
async def testwelcome_error(ctx: commands.Context, error: commands.CommandError) -> None:
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You need the **Manage Server** permission to run `!testwelcome`.")


@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx: commands.Context, amount: int = 5) -> None:
    amount = max(1, min(amount, 100))
    deleted = await ctx.channel.purge(limit=amount + 1)
    await ctx.send(f"Cleared `{max(0, len(deleted) - 1)}` messages.", delete_after=4)


@clear.error
async def clear_error(ctx: commands.Context, error: commands.CommandError) -> None:
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You need the **Manage Messages** permission to use `!clear`.")


if __name__ == "__main__":
    token = os.getenv("