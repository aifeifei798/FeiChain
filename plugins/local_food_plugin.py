# plugins/local_food_plugin.py

import time
import random
from . import BasePlugin
from event_bus import event_bus

FOOD_PROMPT = """
**任务**: 你是“花语仙子”，一位精通“{domain_expertise}”的美食家。为“{user_nickname}”推荐【{item_name}】。
- **她的核心主题**: {core_themes}
**要求**:
1. 详细解释为什么推荐【{item_name}】，它如何与当地文化和核心主题关联。
2. 推荐理由不少于150字，并融入3-5个`#兴趣点#`标签。
3. 直接写推荐理由，不要加任何标题或格式。
"""


class LocalFoodPlugin(BasePlugin):
    PLUGIN_NAME = "local_food"
    PLUGIN_TITLE = "当地特色美食推荐"
    PLUGIN_ORDER = 22

    def __init__(self, common_args):
        super().__init__(common_args)
        self.core_themes = "探索与成长"
        event_bus.subscribe("core_themes_generated", self.on_core_themes_generated)

    def on_core_themes_generated(self, themes: str):
        self.core_themes = themes

    def get_regional_foods(self):
        return {
            "北海道": ["成吉思汗烤肉", "海胆丼", "白色恋人冰淇淋"],
            "东京": ["文字烧", "江户前寿司", "网红水果三明治"],
            "大阪": ["章鱼烧", "大阪烧", "串炸"],
            "冲绳": ["冲绳苦瓜炒蛋", "海葡萄", "黑糖刨冰"],
            "京都": ["汤豆腐", "抹茶芭菲", "怀石料理的一道小菜"],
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

        foods_pool = self.get_regional_foods()
        selected_region = random.choice(list(foods_pool.keys()))
        selected_foods = random.sample(foods_pool[selected_region], 2)

        print(f"--- Generating Food from Region: {selected_region} ---")

        module_title = f"🍰 你的味蕾奇遇：来自【{selected_region}】的转运美食"
        module_intro = (
            "舌尖上的好运，味蕾间的能量！今天，让我们来一场说走就走的美食旅行！"
        )
        module_texts = [f"### **{module_title}**\n\n> {module_intro}\n"]

        for food_name in selected_foods:
            raw_text = generate_response(
                FOOD_PROMPT,
                *common_llm_args,
                max_tokens=1024,
                user_nickname=user_nickname,
                core_themes=self.core_themes,
                domain_expertise=f"{selected_region}特色美食文化",
                item_name=food_name,
            )
            content = clean_func(raw_text)
            module_texts.append(f"#### **特色美食：{food_name}**\n{content}\n")
            time.sleep(1)

        return "\n".join(module_texts)
