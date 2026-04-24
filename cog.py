import discord
from discord.ext import commands


class RolesBack(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.services = getattr(bot, 'r4_services', None)
        if self.services is None:
            raise RuntimeError('R4Bot runtime services are not available on bot.r4_services')

    @commands.Cog.listener()
    async def on_member_join(self, member):
        author_id = str(member.id)
        server_id = str(member.guild.id)
        roles_data = self.services.firebase.get_from_record(server_id, 'UserRoles', author_id)
        if not roles_data:
            return

        roles = [int(role_id) for role_id in roles_data.get('roles', []) if role_id and role_id != str(member.guild.id)]
        roles_to_add = [discord.utils.get(member.guild.roles, id=role_id) for role_id in roles]
        roles_to_add = [role for role in roles_to_add if role is not None]
        if roles_to_add:
            await member.add_roles(*roles_to_add)

    @commands.Cog.listener()
    async def on_member_remove(self, member):
        roles_ids = [str(role.id) for role in member.roles if role.id != member.guild.id]
        author_id = str(member.id)
        server_id = str(member.guild.id)
        self.services.firebase.update_record(server_id, 'UserRoles', author_id, {'roles': roles_ids})


def setup(bot):
    bot.add_cog(RolesBack(bot))
