# plugins/fun_poem_plugin.py

import time
from . import BasePlugin
from event_bus import event_bus

HAIKU_PROMPT = """
**任务**: 你是“花语仙子”，也是一位诗人。根据“{user_nickname}”今日的塔罗牌【{tarot_card}】和核心主题“{core_themes}”，为她创作一首充满意境和祝福的开运短诗（现代诗或俳句风格均可）。
**要求**: 诗歌要简洁、优美，并蕴含鼓励的力量。直接写诗，不要加任何标题或解释。
"""


class FunPoemPlugin(BasePlugin):
    PLUGIN_NAME = "fun_poem"
    PLUGIN_TITLE = "开运短诗"
    PLUGIN_ORDER = 32

    def __init__(self, common_args):
        super().__init__(common_args)
        self.core_themes = "探索与成长"
        event_bus.subscribe("core_themes_generated", self.on_core_themes_generated)

    def on_core_themes_generated(self, themes: str):
        self.core_themes = themes

    def generate_content(self, user_data: dict) -> str:
        generate_response = self.common_args["generate_response_func"]
        clean_func = self.common_args["clean_func"]
        common_llm_args = (
            self.common_args["llm_client"],
            self.common_args["config"].LOCAL_MODEL_NAME,
            self.common_args["config"].LOCAL_MODEL_MAX_CONTEXT,
        )

        user_nickname = user_data["nickname"]
        tarot_card = user_data["tarot_card"]

        haiku_raw = generate_response(
            HAIKU_PROMPT,
            *common_llm_args,
            max_tokens=512,
            user_nickname=user_nickname,
            tarot_card=tarot_card,
            core_themes=self.core_themes,
        )
        haiku_text = clean_func(haiku_raw)
        time.sleep(1)

        return f"### **📜 你的专属开运短诗**\n\n> {haiku_text}"
