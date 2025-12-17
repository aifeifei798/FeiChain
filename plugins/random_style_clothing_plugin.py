# plugins/random_style_clothing_plugin.py

import time
import random
from . import BasePlugin
from event_bus import event_bus

CLOTHING_PROMPT = """
**任务**: 你是“花语仙子”，一位精通时尚穿搭的AI专家。为“{user_nickname}”推荐一套【{item_name}】。
- **她的核心主题**: {core_themes}
**要求**:
1. 详细解释这套穿搭的搭配方案和推荐理由。
2. 推荐理由不少于150字，并融入3-5个`#兴趣点#`标签。
3. 直接写推荐理由，不要加任何标题或格式。
"""


class RandomStyleClothingPlugin(BasePlugin):
    PLUGIN_NAME = "random_clothing"
    PLUGIN_TITLE = "随机风格穿搭推荐"
    PLUGIN_ORDER = 21

    def __init__(self, common_args):
        super().__init__(common_args)
        self.core_themes = "探索与成长"
        event_bus.subscribe("core_themes_generated", self.on_core_themes_generated)

    def on_core_themes_generated(self, themes: str):
        self.core_themes = themes

    def get_clothing_styles(self):
        return {
            "元气校园风": "一种充满活力和青春感的校园风格穿搭",
            "甜酷辣妹风": "一种结合了甜美与帅酷元素的个性穿搭",
            "森系文艺风": "一种自然、舒适、偏向大地色系的文艺风格穿搭",
            "复古港风": "一种致敬80、90年代香港电影风格的穿搭",
        }

    def generate_content(self, user_data: dict) -> str:
        generate_response = self.common_args["generate_response_func"]
        clean_func = self.common_args["clean_func"]
        common_llm_args = (
            self.common_args["llm_client"],
            self.common_args["config"].LOCAL_MODEL_NAME,
            self.common_args["config"].LOCAL_MODEL_MAX_CONTEXT,
        )

        user_nickname = user_data["nickname"]

        styles_pool = self.get_clothing_styles()
        selected_styles_names = random.sample(list(styles_pool.keys()), 2)

        module_title = "💖 你的闪耀气场：随机风格穿搭"
        module_intro = (
            "穿上好运，如同穿上自信的魔法袍！今天，花语仙子为你带来了随机的风格灵感！"
        )
        module_texts = [f"### **{module_title}**\n\n> {module_intro}\n"]

        for style_name in selected_styles_names:
            print(f"--- Generating Clothing Style: {style_name} ---")
            raw_text = generate_response(
                CLOTHING_PROMPT,
                *common_llm_args,
                max_tokens=1024,
                user_nickname=user_nickname,
                core_themes=self.core_themes,
                item_name=f"一套【{style_name}】",
            )
            content = clean_func(raw_text)
            module_texts.append(f"#### **风格推荐：{style_name}**\n{content}\n")
            time.sleep(1)

        return "\n".join(module_texts)
