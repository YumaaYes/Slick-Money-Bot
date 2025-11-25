import discord
from discord.ext import commands
import os

from dotenv import load_dotenv
load_dotenv()

# ROLE CONFIG
TRIGGER_ROLE_ID = 1440555122492051659   # role they must have or be above
GRANT_ROLE_ID   = 1442677069032063026   # role to automatically give

intents = discord.Intents.default()
intents.members = True
intents.guilds = True
intents.message_content = True

bot = commands.Bot(command_prefix="!", intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

async def check_and_give_role(member: discord.Member):
    guild = member.guild
    
    trigger_role = guild.get_role(TRIGGER_ROLE_ID)
    grant_role = guild.get_role(GRANT_ROLE_ID)

    if trigger_role is None or grant_role is None:
        return

    highest_role = member.top_role

    # If their highest role is equal or above the trigger role
    if highest_role.position >= trigger_role.position:
        if grant_role not in member.roles:
            try:
                await member.add_roles(grant_role)
                print(f"Gave {grant_role.name} to {member.display_name}")
            except discord.Forbidden:
                print("Bot lacks permission to add roles.")
            except Exception as e:
                print("Error giving role:", e)


# Trigger on join
@bot.event
async def on_member_join(member):
    await check_and_give_role(member)


# Trigger on role change
@bot.event
async def on_member_update(before, after):
    await check_and_give_role(after)


# -------------------------------------
# 📌 COMMAND: Scan all members manually
# -------------------------------------
@bot.command()
@commands.has_permissions(administrator=True)
async def scanroles(ctx):
    print("sdohtsdlkg")
    await ctx.send("🔍 Scanning all members. This may take a moment...")

    count = 0
    failed = 0

    for member in ctx.guild.members:
        try:
            await check_and_give_role(member)
            count += 1
        except Exception:
            failed += 1

    await ctx.send(f"✅ Scan complete!\nChecked: **{count}** members\nErrors: **{failed}**")


# Permission error handler
@scanroles.error
async def scanroles_error(ctx, error):
    if isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ You need **Administrator** permission to use this command.")
    else:
        await ctx.send("❌ An error occurred while trying to run the command.")


bot.run(os.getenv("BOT_TOKEN"))
