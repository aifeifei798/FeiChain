# plugins/surprise_egg_plugin.py

import time
import random
from . import BasePlugin
from event_bus import event_bus

EGG_PROMPT = """
**任务**: 你是“花语仙子”。为一个幸运的用户“{user_nickname}”送上一个特别的、意想不到的祝福或一个关于花朵的神秘小故事。
**要求**: 内容要惊喜、有趣、温暖，出乎意料。直接写，不要加任何标题或解释。
"""


class SurpriseEggPlugin(BasePlugin):
    PLUGIN_NAME = "surprise_egg"
    PLUGIN_TITLE = "惊喜彩蛋"
    PLUGIN_ORDER = 80

    def __init__(self, common_args):
        super().__init__(common_args)
        # 从配置文件接收参数，如果没提供，就用默认值
        self.trigger_probability = 0.3  # 默认概率

    def set_params(self, params: dict):
        """一个用于接收独立参数的方法"""
        if params and "trigger_probability" in params:
            self.trigger_probability = float(params["trigger_probability"])
            print(
                f"--- [{self.PLUGIN_TITLE}] 触发概率已设置为: {self.trigger_probability}"
            )

    def generate_content(self, user_data: dict) -> str:
        # 使用 self.trigger_probability
        if random.random() > self.trigger_probability:
            print(f"--- [插件跳过] {self.PLUGIN_TITLE} (未触发) ---")
            return ""

        print(f"🎉 恭喜你！触发了花语仙子的特别祝福！ 🎉")

        generate_response = self.common_args["generate_response_func"]
        clean_func = self.common_args["clean_func"]
        common_llm_args = (
            self.common_args["llm_client"],
            self.common_args["config"].LOCAL_MODEL_NAME,
            self.common_args["config"].LOCAL_MODEL_MAX_CONTEXT,
        )

        user_nickname = user_data["nickname"]

        raw_text = generate_response(
            EGG_PROMPT, *common_llm_args, max_tokens=1024, user_nickname=user_nickname
        )
        content = clean_func(raw_text)
        time.sleep(1)

        return f"### **🥚 幸运彩蛋：来自仙子的神秘赠礼**\n\n{content}"
