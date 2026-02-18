import sqlite3
import random
from pathlib import Path
from nonebot import on_command
from nonebot.adapters import Event
from nonebot.adapters.gewechat import Bot
from nonebot.params import CommandArg
from nonebot.adapters.gewechat.message import Message

DB_PATH = Path("data/stats.db")

# 初始化菜谱表
def init_recipe_db():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # 存储群聊ID、菜名、添加者
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            group_id TEXT,
            food_name TEXT,
            added_by TEXT
        )
    ''')
    # 预置一些基础菜单
    cursor.execute("SELECT count(*) FROM recipes")
    if cursor.fetchone()[0] == 0:
        base_foods = ["黄焖鸡米饭", "螺蛳粉", "疯狂星期四", "萨莉亚", "便利店关东煮", "兰州拉面", "麦当劳", "肯德基"]
        for food in base_foods:
            cursor.execute("INSERT INTO recipes (group_id, food_name, added_by) VALUES (?, ?, ?)", 
                           ("global", food, "system"))
    conn.commit()
    conn.close()

init_recipe_db()

# --- 指令处理 ---

# 1. 随机抽取
eat_what = on_command("吃什么", aliases={"今天吃什么", "去哪吃"}, priority=5)

@eat_what.handle()
async def handle_pick(bot: Bot, event: Event):
    event_dict = event.dict()
    group_id = event_dict.get("room_id", "global")
    
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    # 抽取该群自定义的菜品 + 全局菜品
    cursor.execute("SELECT food_name FROM recipes WHERE group_id = ? OR group_id = 'global'", (group_id,))
    foods = [row[0] for row in cursor.fetchall()]
    conn.close()

    if foods:
        result = random.choice(foods)
        await eat_what.finish(f"🍴 建议试试：{result}！")
    else:
        await eat_what.finish("😅 菜谱空空如也，快用 [添加菜品] 指令丰富一下吧！")

# 2. 添加菜品
add_food = on_command("添加菜品", aliases={"加菜"}, priority=5)

@add_food.handle()
async def handle_add(bot: Bot, event: Event, args: Message = CommandArg()):
    food = args.extract_plain_text().strip()
    if not food:
        await add_food.finish("⚠️ 请输入菜名，例如：添加菜品 螺蛳粉")
        return

    event_dict = event.dict()
    group_id = event_dict.get("room_id", "global")
    user_name = event_dict.get("nick_name") or "群友"

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("INSERT INTO recipes (group_id, food_name, added_by) VALUES (?, ?, ?)", 
                   (group_id, food, user_name))
    conn.commit()
    conn.close()
    
    await add_food.finish(f"✅ 已将 {food} 加入本群豪华午餐阵容！")