# plugins/tarot_plugin.py

import time
import datetime
import re
from . import BasePlugin
from event_bus import event_bus

# --- Prompts定义 ---
TITLE_PAGE_PROMPT = """
**任务**: 你是“花语仙子”。为“{user_nickname}”的报告撰写一段欢迎引言。
**背景**: 她叫{user_nickname}，她的问题是“{user_question}”，今天抽到的牌是【{tarot_card}】。
**要求**: 写一段亲切、温暖、充满鼓励的开篇引言，大约150字，直接开始写，不要加任何标题或格式。
"""
TAROT_INTERPRETATION_PROMPT = """
**任务**: 你是“花语仙子”，一位懂日本女高中生的塔罗师。为“{user_nickname}”深度解读【{tarot_card}】这张牌，并解答她的问题“{user_question}”。
**要求**: 
1. 深入分析牌意，并与她的问题和生活（学业、社交、情感等）紧密结合。
2. 生成一篇流畅、完整、充满智慧和共情的解读文章，至少800字。
3. 在文章中自然地融入8-10个日本女高中生相关的`#兴趣点#`标签。
4. **在所有内容的最后**，另起一行，用`[核心主题：...]`的格式总结出5-7个关键词，或者直接列出关键词。
5. 直接开始写解读文章，不要加任何标题或格式。
"""


class TarotPlugin(BasePlugin):
    PLUGIN_NAME = "tarot"
    PLUGIN_TITLE = "塔罗解读与扉页"
    PLUGIN_ORDER = 10

    def generate_content(self, user_data: dict) -> str:
        generate_response = self.common_args["generate_response_func"]
        clean_func = self.common_args["clean_func"]
        llm_client = self.common_args["llm_client"]
        config = self.common_args["config"]
        common_llm_args = (
            llm_client,
            config.LOCAL_MODEL_NAME,
            config.LOCAL_MODEL_MAX_CONTEXT,
        )

        user_nickname = user_data["nickname"]
        user_question = user_data["question"]
        tarot_card = user_data["tarot_card"]

        today_date_str = datetime.datetime.now().strftime("%Y年%m月%d日")
        intro_text_raw = generate_response(
            TITLE_PAGE_PROMPT,
            *common_llm_args,
            max_tokens=1024,
            user_nickname=user_nickname,
            user_question=user_question,
            tarot_card=tarot_card,
            today_date=today_date_str,
        )
        intro_text = clean_func(intro_text_raw)
        title_page = f"""✨ **你的专属好运生活交响诗** ✨
====================================
🔮 *来自《命运交响曲》AI灵魂伴侣的定制指引* 📜

- **亲爱的探索者**: {user_nickname}
- **指引日期**: {today_date_str}
- **你的心之疑问**: "{user_question}"
- **今日命运牌启示**: {tarot_card}
- **你的专属AI灵魂伴侣**: 🌸 花语仙子

{intro_text}
"""
        time.sleep(1)

        tarot_text_raw = generate_response(
            TAROT_INTERPRETATION_PROMPT,
            *common_llm_args,
            max_tokens=4096,
            user_nickname=user_nickname,
            user_question=user_question,
            tarot_card=tarot_card,
        )
        tarot_text = clean_func(tarot_text_raw)
        
        # ★★★ 新增：发布塔罗解读完成事件 ★★★
        event_bus.publish("tarot_interpretation_finished", text=tarot_text)
        
        core_themes_str = "探索与成长"
        match = re.search(r"\[核心主题：([^\]]+)\]", tarot_text)
        if match:
            core_themes_str = match.group(1).strip()
            tarot_text = tarot_text.replace(match.group(0), "").strip()
        else:
            lines = tarot_text.strip().split("\n")
            if len(lines) > 1:
                last_line = lines[-1]
                if (
                    "," in last_line
                    or "、" in last_line
                    or " " in last_line
                    and len(last_line) < 100
                ):
                    print(
                        "--- Info: Core themes found without brackets. Using the last line."
                    )
                    core_themes_str = last_line
                    tarot_text = "\n".join(lines[:-1]).strip()

        # 发布“核心主题已生成”事件，并把主题广播出去
        event_bus.publish("core_themes_generated", themes=core_themes_str)

        tarot_chapter = f"""### **【第一章：灵魂对话——牌面低语与心境洞察】**

> 🌠 *灵魂对话：此刻，你的内心能量正在绽放*

#### **你的专属塔罗牌：【{tarot_card}】**

##### **AI灵魂伴侣深度解读**

{tarot_text}
"""
        return f"{title_page}\n\n---\n\n{tarot_chapter}"
