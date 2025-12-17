# plugins/theme_extractor_plugin.py

import re
from . import BasePlugin
from event_bus import event_bus

THEME_PROMPT = """
**任务**: 你是AI摘要助手。请阅读以下塔罗牌解读文章，并从中提炼出5-7个核心主题关键词。
**要求**: 必须严格按照 `[核心主题：主题1, 主题2, ...]` 的格式输出，不要有任何其他文字。

**文章内容**:
{tarot_interpretation_text}
"""


class ThemeExtractorPlugin(BasePlugin):
    PLUGIN_NAME = "theme_extractor"
    PLUGIN_TITLE = "核心主题提取器"
    PLUGIN_ORDER = 11  # 紧跟在塔罗解读之后

    def __init__(self, common_args):
        super().__init__(common_args)
        self.tarot_text = ""
        event_bus.subscribe("tarot_interpretation_finished", self.on_tarot_finished)

    def on_tarot_finished(self, text: str):
        self.tarot_text = text

    def generate_content(self, user_data: dict) -> str:
        if not self.tarot_text:
            print("--- [ThemeExtractor] 未收到塔罗解读文本，跳过执行。")
            return ""

        generate_response = self.common_args["generate_response_func"]
        common_llm_args = (
            self.common_args["llm_client"],
            self.common_args["config"].LOCAL_MODEL_NAME,
            self.common_args["config"].LOCAL_MODEL_MAX_CONTEXT,
        )

        raw_text = generate_response(
            THEME_PROMPT,
            *common_llm_args,
            max_tokens=256,
            tarot_interpretation_text=self.tarot_text,
        )

        match = re.search(r"\[核心主题：([^\]]+)\]", raw_text)
        if match:
            core_themes_str = match.group(1).strip()
            print(f"--- Core Themes Extracted by Plugin: {core_themes_str} ---")
            event_bus.publish("core_themes_generated", themes=core_themes_str)
        else:
            print("--- [ThemeExtractor] 未能提取到核心主题。")

        # 这个插件不产生报告内容，只发布事件，所以返回空字符串
        return ""
