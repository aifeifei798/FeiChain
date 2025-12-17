# plugins/spirit_animal_plugin.py

import time
from . import BasePlugin
from event_bus import event_bus

SPIRIT_ANIMAL_PROMPT = """
**任务**: 你是“花语仙子”，能洞察灵魂的本质。根据“{user_nickname}”的愿望“{user_question}”和今日的核心主题“{core_themes}”，为她匹配一个专属的“守护灵”或“神兽”。
**要求**:
1.  为这个守护灵命名。
2.  描述它的外形、性格和特殊能力。
3.  解释为什么它会成为“{user_nickname}”的守护灵，它如何帮助她实现愿望。
4.  直接写描述，不要加任何标题或解释。
"""


class SpiritAnimalPlugin(BasePlugin):
    PLUGIN_NAME = "spirit_animal"
    PLUGIN_TITLE = "专属守护灵"
    PLUGIN_ORDER = 31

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
        user_question = user_data["question"]

        raw_text = generate_response(
            SPIRIT_ANIMAL_PROMPT,
            *common_llm_args,
            max_tokens=1024,
            user_nickname=user_nickname,
            user_question=user_question,
            core_themes=self.core_themes,
        )
        content = clean_func(raw_text)
        time.sleep(1)

        return f"### **🦄 你的专属守护灵**\n\n{content}"
