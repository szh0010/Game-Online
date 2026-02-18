import sqlite3
from pathlib import Path
from nonebot import on_message, on_command
from nonebot.adapters import Event  # 使用通用的基类导入
from nonebot.adapters.gewechat import Bot

# 数据库文件路径
DB_PATH = Path("data/stats.db")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS poop_log (
            group_id TEXT,
            user_id TEXT,
            user_name TEXT,
            count INTEGER,
            created_at DATE DEFAULT (DATE('now', 'localtime'))
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- 逻辑部分 ---

poop_monitor = on_message(priority=10, block=False)

@poop_monitor.handle()
async def handle_poop(bot: Bot, event: Event):
    # 使用 dict 方式获取属性，避免类名不匹配的麻烦
    event_dict = event.dict()
    
    # 判定是否为群聊：Gewechat 协议中群消息通常含有 room_id
    room_id = event_dict.get("room_id")
    if not room_id:
        return 

    # 获取消息内容
    content = event.get_plaintext()
    num = content.count("💩")
    
    if num > 0:
        user_id = event_dict.get("wxid") or event_dict.get("from_user")
        user_name = event_dict.get("nick_name") or event_dict.get("sender_name") or "拉屎大王"

        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO poop_log (group_id, user_id, user_name, count)
            VALUES (?, ?, ?, ?)
        ''', (room_id, user_id, user_name, num))
        conn.commit()
        conn.close()

poop_rank = on_command("今日拉屎榜", aliases={"拉屎排行"}, priority=5)

@poop_rank.handle()
async def show_today_rank(bot: Bot, event: Event):
    event_dict = event.dict()
    room_id = event_dict.get("room_id")
    
    if not room_id:
        await poop_rank.finish("请在群聊中使用此功能。")
        return

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT user_name, SUM(count) as total FROM poop_log 
        WHERE group_id = ? AND created_at = DATE('now', 'localtime')
        GROUP BY user_id ORDER BY total DESC LIMIT 10
    ''', (room_id,))
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        await poop_rank.finish("今天还没人拉屎呢。")

    msg = "💩 今日拉屎大王榜 💩\n"
    for i, (name, count) in enumerate(rows, 1):
        msg += f"第{i}名：{name} - {count}次\n"
    
    await poop_rank.finish(msg)