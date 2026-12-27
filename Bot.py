import os
import discord
from discord.ext import commands
from dotenv import load_dotenv

load_dotenv()

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)


@bot.event
async def on_ready():
    await bot.change_presence(
        activity=discord.Activity(
            type=discord.ActivityType.watching,
            name="Glacier Server",
        )
    )
    print(f"Online as {bot.user} (ID: {bot.user.id})")


@bot.event
async def on_member_join(member: discord.Member):
    channel = member.guild.system_channel
    if channel is None:
        return

    embed = discord.Embed(
        title="❄️ Welcome to Glacier",
        description=f"Welcome {member.mention} to **{member.guild.name}**! You are member **#{member.guild.member_count}**.",
        color=0x00E5FF,
    )
    if member.display_avatar:
        embed.set_thumbnail(url=member.display_avatar.url)
    embed.set_footer(text="Glacier AntiCheat Community")

    try:
        await channel.send(embed=embed)
    except discord.Forbidden:
        pass


@bot.command()
async def ping(ctx: commands.Context):
    latency_ms = round(bot.latency * 1000)
    await ctx.send(f"❄️ Pong! `{latency_ms}ms`")


@bot.command()
async def glacier(ctx: commands.Context):
    embed = discord.Embed(
        title="❄️ Glacier AntiCheat",
        description="Official protection suite for Paper, Purpur, Spigot, and Folia servers.",
        color=0x00E5FF,
    )
    embed.add_field(
        name="Editions",
        value="• **Frost** (Free)\n• **Blizzard** (Paid)\n• **Glacier Enterprise** (Full Ghost-Client)",
        inline=False,
    )
    embed.add_field(
        name="Website",
        value="https://legendary-cascaron-0e5d24.netlify.app/",
        inline=False,
    )
    embed.set_footer(text="Glacier Protocol")
    await ctx.send(embed=embed)


@bot.command()
@commands.has_permissions(manage_messages=True)
async def clear(ctx: commands.Context, amount: int = 5):
    amount = max(1, min(amount, 100))
    deleted = await ctx.channel.purge(limit=amount + 1)
    msg = await ctx.send(f"❄️ Cleared `{max(0, len(deleted) - 1)}` messages.")
    await msg.delete(delay=3)


@clear.error
async def clear_error(ctx: commands.Context, error: commands.CommandError):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("You need the **Manage Messages** permission to use `!clear`.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("Usage: `!clear <number>` (example: `!clear 10`).")


token = os.getenv("DISCORD_TOKEN")
if not token:
    raise RuntimeError("Missing DISCORD_TOKEN environment variable.")

bot.run(token)