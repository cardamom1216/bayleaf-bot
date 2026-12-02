from __future__ import annotations
import discord
import os
from discord.ext import commands
from dotenv import load_dotenv

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bayleaf = commands.Bot(command_prefix="?", intents=intents)

color_dict = {
    "🟥": 1576044011377000580,
    "🟦": 1576044429268226088,
    "🟪": 1576044508595093594,
    "🟩": 1576044555952726016,
    "🟧": 1576044627763662848,
    "🟨": 1576044704221626530,
}

# GARY ROLE IDS [TEMP]
# red 1574628396829380772
# blue 1574628141824213083
# purpl 1574628173264719932
# green 1574628028833865728
# orang 1574628249177165946
# yello 1574628207376867470

color_message_id = 0

@bayleaf.command() # when calling ?color 
@commands.has_permissions(manage_roles=True)
async def color(ctx):
    
    #getting the color message id
    global color_message_id
    
    embed = discord.Embed(
        title = "pick your color :3",
        description= "reacting gives you a color...",
        color = discord.Color.blurple(),
    )

    for emoji, role_id in color_dict.items():
        role = ctx.guild.get_role(role_id)
        embed.add_field(name = f"{emoji} - {role.name if role else 'role dne'}", value = "", inline = False)
        
    msg = await ctx.send(embed=embed)
    for emoji in color_dict:
        await msg.add_reaction(emoji)
    
    color_message_id = msg.id
    print(f"Color message ID: {msg.id}")

@bayleaf.event
async def on_raw_reaction_add(payload):
    if payload.message_id != color_message_id or payload.user_id == bayleaf.user.id:
        return
    
    role_id = color_dict.get(str(payload.emoji))
    if role_id is None:
        return
    
    guild = bayleaf.get_guild(payload.guild_id)
    member = payload.member
    new_role = guild.get_role(role_id)
    
    #strips any old roles - one color at a time
    old = [r for r in member.roles if r.id in color_dict.values() and r.id != role_id]
    if old:
        await member.remove_roles(*old)
    await member.add_roles(new_role)
    
    channel = bayleaf.get_channel(payload.channel_id) #gets channel info
    message = await channel.fetch_message(payload.message_id) 
    for emoji in color_dict: 
        if emoji != str(payload.emoji):
            await message.remove_reaction(emoji, member)
            

@bayleaf.event
async def on_raw_reaction_remove(payload):
    
    #ignoring other reactions
    if payload.message_id != color_message_id:
        return
        
    role_id = color_dict.get(str(payload.emoji))
    #null case
    if role_id is None: 
        return 
    
    guild = bayleaf.get_guild(payload.guild_id)
    member = guild.get_member(payload.user_id)
    #to get the role object
    to_remove = guild.get_role(role_id)

    #removal of roles
    await member.remove_roles(to_remove)

def command_cutter(text):
    return text.strip()
   
def is_null_or_whitespace(s: str | None) -> bool:
    return not s or not s.strip()

@bayleaf.command()
async def echo(ctx, *, text:str):
    await ctx.send(command_cutter(text))
    
@bayleaf.command()
async def shout(ctx, *, text:str):
    formatted = command_cutter(text).upper()
    await ctx.send(f"‼️🗣️ {formatted} 🗣️‼️")

#@bayleaf.command()
#async def keep()

@bayleaf.command() #creates a poll
async def yesno(ctx, *, text = None):
    
    #the question would be contained in the message content
    if is_null_or_whitespace(text):
            await ctx.send("try asking a question next time.")    
            return

    embed = discord.Embed(
        title = f"¿ {text} ?",
        color = discord.Color.dark_magenta(),
    )
    
    embed.add_field(name = "✅ hell yeah", value = "", inline = False)
    embed.add_field(name = "❎ fuck no", value = "", inline = False)
    
    msg = await ctx.send(embed=embed)
    await msg.add_reaction("👍")
    await msg.add_reaction("👎")

#@bayleaf.event
#async def welcome(payload):

@bayleaf.event
async def on_ready():
    print(f"Logged in as {bayleaf.user}")

load_dotenv()
bayleaf.run(os.getenv("DISCORD_TOKEN"))
