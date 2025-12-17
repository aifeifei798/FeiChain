# plugins/energymap_plugin.py

import re
from . import BasePlugin
from event_bus import event_bus

# --- 把Prompt直接定义在插件内部 ---
ENERGY_MAP_PROMPT = """
**任务**: 你是“AI能量分析师”。为“{user_nickname}”的专属报告撰写一段关于“能量图谱”的概述。
- **她的核心主题**: {core_themes}
**要求**: 解释这份能量图谱的意义和价值，鼓励她通过图谱看懂自己、掌控未来。写一段约150字的概述，直接开始写，不要加任何标题或格式。
"""


class EnergyMapPlugin(BasePlugin):
    PLUGIN_NAME = "energy_map"
    PLUGIN_TITLE = "能量图谱"
    PLUGIN_ORDER = 90

    def __init__(self, common_args):
        super().__init__(common_args)
        self.collected_text = ""
        self.core_themes = "探索与成长"
        event_bus.subscribe("core_themes_generated", self.on_core_themes_generated)
        event_bus.subscribe("content_part_generated", self.on_content_part_generated)

    def on_core_themes_generated(self, themes: str):
        self.core_themes = themes

    def on_content_part_generated(self, content: str):
        self.collected_text += content + "\n"

    # ★★★ 终极修复点 ★★★
    # 作为一个类的方法，第一个参数必须是 self
    def extract_hashtags(self, text_blob: str) -> list:
        """从一大段文本中提取所有不重复的#标签# (支持中文)"""
        # [^#\s]+ 匹配一个或多个不是'#'也不是空白字符的任何字符
        hashtags = re.findall(r"#([^#\s]+)#", text_blob)
        # 重新加上#号，并去重排序
        unique_hashtags = sorted(list(set([f"#{tag}#" for tag in hashtags])))
        return unique_hashtags

    def generate_content(self, user_data: dict) -> str:
        # 从通用工具箱获取所需函数和配置
        generate_response = self.common_args["generate_response_func"]
        llm_client = self.common_args["llm_client"]
        config = self.common_args["config"]
        clean_func = self.common_args["clean_func"]
        common_llm_args = (
            llm_client,
            config.LOCAL_MODEL_NAME,
            config.LOCAL_MODEL_MAX_CONTEXT,
        )

        user_nickname = user_data["nickname"]

        # 1. 让LLM生成概述文本
        energy_map_overview_raw = generate_response(
            ENERGY_MAP_PROMPT,
            *common_llm_args,
            max_tokens=1024,
            user_nickname=user_nickname,
            core_themes=self.core_themes,
        )
        energy_map_overview = clean_func(energy_map_overview_raw)

        # 2. 从收集到的所有文本中提取Hashtag
        all_hashtags = self.extract_hashtags(self.collected_text)

        # 3. 构建关键词列表的Markdown字符串
        map_list_str = "#### **今日能量关键词**\n\n"
        if all_hashtags:
            tags_in_columns = []
            col_count = 3
            for i in range(0, len(all_hashtags), col_count):
                tags_in_columns.append("     ".join(all_hashtags[i : i + col_count]))
            map_list_str += "\n\n".join(tags_in_columns)
        else:
            map_list_str += "今日暂无特别的能量关键词。"

        # 4. 拼接成最终的章节内容
        return f"### **✨ 你的专属能量图谱：看懂自己，掌控未来**\n\n{energy_map_overview}\n\n---\n{map_list_str}"
