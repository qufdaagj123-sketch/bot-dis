import discord
import asyncio

intents = discord.Intents.default()
intents.message_content = True
intents.members = True  # Nhận diện thành viên mới
bot = discord.Client(intents=intents)

# Biến để kiểm soát việc dừng spam
spam_tasks = {}

@bot.event
async def on_ready():
    print(f'Đã đăng nhập thành công với tên: {bot.user}')

# --- TÍNH NĂNG 1: TỰ ĐỘNG CHÀO THÀNH VIÊN MỚI ---
@bot.event
async def on_member_join(member):
    for channel in member.guild.text_channels:
        if "chat" in channel.name or "general" in channel.name or "chung" in channel.name:
            await channel.send(f"🎉 Chào mừng {member.mention} đã đến với vựa muối của tụi mình! Chúc ông bạn có những phút giây cười bể bụng ở đây nhé! 🔥🔥🔥")
            break

# --- TÍNH NĂNG 2: XỬ LÝ CÁC LỆNH QUẢN LÝ ---
@bot.event
async def on_message(message):
    global spam_tasks
    if message.author == bot.user:
        return

    # Lệnh: !help (Bảng menu hướng dẫn)
    if message.content == "!help":
        help_text = (
            "🛠️ **BẢNG MENU QUẢN LÝ NHÓM (BOT NHẬT)** 🛠️\n\n"
            "📌 `!help` - Hiển thị bảng danh sách lệnh này.\n"
            "🧹 `!clear [số lượng]` - Xóa nhanh số lượng tin nhắn chỉ định (ví dụ: `!clear 10`).\n"
            "🗑️ `!clear all` - Xóa sạch toàn bộ tin nhắn trong kênh hiện tại.\n"
            "🔥 `!spam [emoji]` - Bắt đầu spam liên tục biểu tượng cảm xúc (ví dụ: `!spam 💀`).\n"
            "🛑 `!stop` - Dừng ngay tiến trình spam lại.\n"
        )
        await message.channel.send(help_text)
        return

    # Lệnh: !clear all (Xóa hết tin nhắn trong kênh hiện tại)
    if message.content == "!clear all":
        try:
            await message.channel.purge(limit=1000) # Xóa tối đa 1000 tin nhắn gần nhất
            return
        except Exception as e:
            await message.channel.send(f"Không xóa được toàn bộ chat! Hãy cấp quyền 'Manage Messages' cho bot nhé. Lỗi: {e}")
            return

    # Lệnh: !clear [số lượng] (Xóa số lượng cụ thể)
    if message.content.startswith("!clear"):
        try:
            parts = message.content.split()
            if len(parts) > 1 and parts[1] != "all":
                limit = int(parts[1])
                await message.channel.purge(limit=limit + 1)
            return
        except Exception as e:
            await message.channel.send(f"Lỗi khi xóa chat: {e}")
            return

    # Lệnh: !spam [emoji] (Spam liên tục cho đến khi gặp !stop)
    if message.content.startswith("!spam"):
        parts = message.content.split()
        emoji = parts[1] if len(parts) > 1 else "🔥"
        channel_id = message.channel.id
        
        if channel_id in spam_tasks and not spam_tasks[channel_id].done():
            await message.channel.send("Bot đang spam ở kênh này rồi, gõ `!stop` trước nhé!")
            return

        async def spam_loop():
            try:
                while True:
                    await message.channel.send(emoji)
                    await asyncio.sleep(0.8) # Nghỉ 0.8 giây giữa mỗi lần gửi để tránh bị Discord khóa
            except asyncio.CancelledError:
                pass

        spam_tasks[channel_id] = asyncio.create_task(spam_loop())
        await message.channel.send(f"Đã bắt đầu spam {emoji}! Gõ `!stop` để dừng lại.")
        return

    # Lệnh: !stop (Dừng spam)
    if message.content == "!stop":
        channel_id = message.channel.id
        if channel_id in spam_tasks and not spam_tasks[channel_id].done():
            spam_tasks[channel_id].cancel()
            await message.channel.send("🛑 Đã dừng spam theo lệnh của đại cá! Phù...")
        else:
            await message.channel.send("Làm gì có tiến trình spam nào đang chạy đâu mà dừng hả ông tướng! 😅")
        return

# Cấu hình Discord Bot Token của bạn
bot.run('MTU0MDc5MzM0MjQ0MTI5MTkxNw.G9_JI7.UtlDkyhB9WqfjfVSP5cZqGj3a9_k4NckNUyDnU')
