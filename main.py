from __future__ import annotations
import discord
import os
from discord.ext import commands
from dotenv import load_dotenv
import config
import recipes 

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bayleaf = commands.Bot(command_prefix= config.PREFIX, intents=intents)

@bayleaf.command() # when calling ?color 
@commands.has_permissions(manage_roles=True)
async def color(ctx):
    
    embed = discord.Embed(
        title = "pick your color :3",
        description= "reacting gives you a color...",
        color = discord.Color.blurple(),
    )

    for emoji, role_id in config.color_dict.items():
        role = ctx.guild.get_role(role_id)
        embed.add_field(name = f"{emoji} - {role.name if role else 'role dne'}", value = "", inline = False)
        
    msg = await ctx.send(embed=embed)
    for emoji in config.color_dict:
        await msg.add_reaction(emoji)
    
    config.color_message_id = msg.id
    print(f"Color message ID: {msg.id}")

@bayleaf.event
async def on_raw_reaction_add(payload):
    if payload.message_id != config.color_message_id or payload.user_id == bayleaf.user.id:
        return
    
    role_id = config.color_dict.get(str(payload.emoji))
    if role_id is None:
        return
    
    guild = bayleaf.get_guild(payload.guild_id)
    member = payload.member
    new_role = guild.get_role(role_id)
    
    #strips any old roles - one color at a time
    old = [r for r in member.roles if r.id in config.color_dict.values() and r.id != role_id]
    if old:
        await member.remove_roles(*old)
    await member.add_roles(new_role)
    
    channel = bayleaf.get_channel(payload.channel_id) #gets channel info
    message = await channel.fetch_message(payload.message_id) 
    for emoji in config.color_dict: 
        if emoji != str(payload.emoji):
            await message.remove_reaction(emoji, member)
        

@bayleaf.event
async def on_raw_reaction_remove(payload):
    
    #ignoring other reactions
    if payload.message_id != config.color_message_id:
        return
        
    role_id = config.color_dict.get(str(payload.emoji))
    #null case
    if role_id is None: 
        return 
    
    guild = bayleaf.get_guild(payload.guild_id)
    member = guild.get_member(payload.user_id)
    #to get the role object
    to_remove = guild.get_role(role_id)

    #removal of roles
    await member.remove_roles(to_remove)


@bayleaf.command()
async def echo(ctx, *, text:str):
    await ctx.send(config.command_cutter(text))
    
@bayleaf.command()
async def shout(ctx, *, text:str):
    formatted = config.command_cutter(text).upper()
    await ctx.send(f"‼️🗣️ {formatted} 🗣️‼️")

#@bayleaf.command()
#async def keep()

# @bayleaf.command()
# async def recipe(ctx, *, text: str = None):
#     dict_result, item_name, corrected = recipes.get_recipe_json(text)
#     corrected_msg = ""    

#     normalized_name = item_name.split("_").join
    
    
#     if corrected:
#         corrected_msg = "Did you mean... "
#     else:
#         corrected_msg = "Here's the recipe: "
    
#     if(dict_result and item_name is None):
#         await ctx.send("Couldn't find that one. Try again.")
    
#     #lets focus on getting the formatting right and then we can add the images
#     ## - start w/ 
    
#     type = dict_result["type"] #text of type of item ex: minecraft:crafting_shaped
#     category = dict_result["category"] #category of item
#     group = dict_result["group"] #group of item
#     # ^ these three are kinda irrelevance 
    
#     key = dict_result["key"] #getting key(s)
#     pattern = dict_result["pattern"] #pattern (list of multiple strings)
    
    
    
    # embed = discord.Embed(

    #         title = corrected_msg
    #         description = f"{}",
    #         color = discord.Color.blurple(),
    # )
    
    
        
@bayleaf.command() #creates a poll
async def yesno(ctx, *, text = None):
    
    #the question would be contained in the message content
    if config.is_null_or_whitespace(text):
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

def command_cutter(text):
    return text.strip()
   
def is_null_or_whitespace(s: str | None) -> bool:
    return not s or not s.strip()

#@bayleaf.event
#async def welcome(payload):

@bayleaf.event
async def on_ready():
    print(f"Logged in as {bayleaf.user}")

load_dotenv()
bayleaf.run(os.getenv("DISCORD_TOKEN"))
