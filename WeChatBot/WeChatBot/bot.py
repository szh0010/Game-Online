import nonebot
from nonebot.adapters.gewechat import Adapter as GewechatAdapter

# 1. 初始化 NoneBot
nonebot.init()

# 2. 注册适配器
driver = nonebot.get_driver()
driver.register_adapter(GewechatAdapter)

# 3. 加载插件
# 移除原来的 load_from_json，改用下面这一行
nonebot.load_plugins("src/plugins")

if __name__ == "__main__":
    nonebot.run()