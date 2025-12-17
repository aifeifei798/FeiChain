# plugins/farewell_plugin.py

import time
from . import BasePlugin
from event_bus import event_bus

# --- 把Prompt直接定义在插件内部 ---
FAREWELL_PROMPT = """
**任务**: 你是“花语仙子”。为“{user_nickname}”的报告撰写充满鼓励和祝福的结尾寄语。
- **她的核心主题**: {core_themes}
**要求**: 写一段深情、温暖、充满力量的告别语，约300字。直接开始写，不要加任何标题或格式。
"""


class FarewellPlugin(BasePlugin):
    PLUGIN_NAME = "farewell"
    PLUGIN_TITLE = "结尾寄语"
    PLUGIN_ORDER = 100  # 确保是最后一个执行的插件

    def __init__(self, common_args):
        """初始化插件，并订阅所需事件"""
        super().__init__(common_args)
        self.core_themes = "探索与成长"  # 提供一个默认值
        # 订阅“核心主题已生成”事件，当该事件发布时，会调用 self.on_core_themes_generated 方法
        event_bus.subscribe("core_themes_generated", self.on_core_themes_generated)

    def on_core_themes_generated(self, themes: str):
        """
        这是一个回调函数，在接收到 'core_themes_generated' 事件时被调用。
        它会更新本插件实例内的核心主题。
        """
        print(f"--- [{self.PLUGIN_TITLE}] 收到核心主题: '{themes}' ---")
        self.core_themes = themes

    def generate_content(self, user_data: dict) -> str:
        """生成结尾寄语的最终Markdown内容"""
        # --- 从通用工具箱获取所需函数和配置 ---
        generate_response = self.common_args["generate_response_func"]
        llm_client = self.common_args["llm_client"]
        config = self.common_args["config"]
        clean_func = self.common_args["clean_func"]
        common_llm_args = (
            llm_client,
            config.LOCAL_MODEL_NAME,
            config.LOCAL_MODEL_MAX_CONTEXT,
        )

        # --- 从共享数据中获取基本信息 ---
        user_nickname = user_data["nickname"]

        # --- 调用LLM生成结尾寄语文本 ---
        # 注意：这里使用的是 self.core_themes，它是在事件发生时被更新的
        farewell_raw = generate_response(
            FAREWELL_PROMPT,
            *common_llm_args,
            max_tokens=1024,
            user_nickname=user_nickname,
            core_themes=self.core_themes,
        )
        farewell_text = clean_func(farewell_raw)

        time.sleep(1)

        # --- 拼接成最终的章节内容 ---
        return f"### **🎁 命运的祝福与期盼**\n\n{farewell_text}"
