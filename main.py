# main.py

import os
import importlib
import inspect
import time
import random
import datetime
import re
import traceback
import yaml  # 导入新库

# 导入所有需要的工具和配置
import config
from llm_client import local_client, generate_response
from plugins import BasePlugin
from event_bus import event_bus  # 导入全局事件总线


# ==============================================================================
# 通用工具函数区域
# ==============================================================================
def clean_llm_output(raw_text: str) -> str:
    """一个更强的清理函数，移除所有已知的模型“废话”。"""
    if "Error:" in raw_text or "[[解析" in raw_text:
        return raw_text
    meta_responses = [
        "fantastic response",
        "perfectly fulfills",
        "here's the markdown content",
        "okay, here's the",
        "i've made sure to fulfill all your requirements",
    ]
    for meta in meta_responses:
        if meta in raw_text.lower():
            print("--- Info: Detected and removing English meta-response from output.")
            return f"[[模型未按要求生成内容，而是返回了对指令的评价。请尝试更换模型或简化Prompt。]]"
    cleaned_text = re.sub(
        r"--- START OF .*? ---|--- END OF .*? ---|```markdown|```",
        "",
        raw_text,
        flags=re.DOTALL,
    )
    lines = cleaned_text.strip().split("\n")
    if len(lines) > 5:
        repeating_line_marker = "你的专属AI灵魂伴侣"
        indices = [i for i, line in enumerate(lines) if repeating_line_marker in line]
        if len(indices) > 1:
            last_marker_index = indices[-1]
            content_part = "\n".join(lines[last_marker_index + 1 :]).strip()
            if len(content_part) > 50:
                print(f"--- Info: Detected and removed repeating header in the output.")
                return content_part
    return cleaned_text.strip()


# ==============================================================================
# 插件加载器 (从配置文件加载)
# ==============================================================================
def load_plugins_from_config(workflow_name: str, common_args: dict):
    plugins = []
    workflow_file = f"workflows/{workflow_name}.yaml"
    print(f"\n--- 正在从工作流文件 '{workflow_file}' 加载插件... ---")

    try:
        with open(workflow_file, "r", encoding="utf-8") as f:
            workflow_config = yaml.safe_load(f)
    except FileNotFoundError:
        print(f"!!! 错误: 工作流文件 '{workflow_file}' 不存在。")
        return []

    for plugin_config in workflow_config:
        if not plugin_config.get("enabled", False):
            continue

        try:
            module_path, class_name = plugin_config["name"].split(".")
            module = importlib.import_module(f"plugins.{module_path}")
            PluginClass = getattr(module, class_name)

            plugin_instance = PluginClass(common_args)

            plugin_instance.PLUGIN_ORDER = plugin_config.get("order", 999)
            if "params" in plugin_config:
                plugin_instance.set_params(plugin_config["params"])

            plugins.append(plugin_instance)
            print(f"  - 成功加载插件: {plugin_instance.PLUGIN_TITLE}")

        except Exception as e:
            print(f"  - 加载插件失败: {plugin_config['name']}, 错误: {e}")
            traceback.print_exc()

    plugins.sort(key=lambda p: p.PLUGIN_ORDER)

    print(f"\n--- 共加载 {len(plugins)} 个插件, 将按以下顺序执行: ---")
    for p in plugins:
        print(f"  - 顺序 {p.PLUGIN_ORDER}: {p.PLUGIN_TITLE}")

    return plugins


# ==============================================================================
# 用户交互函数
# ==============================================================================
MAJOR_ARCANA_CARDS = [
    "愚者 (The Fool)",
    "魔术师 (The Magician)",
    "女祭司 (The High Priestess)",
    "女皇 (The Empress)",
    "皇帝 (The Emperor)",
    "教皇 (The Hierophant)",
    "恋人 (The Lovers)",
    "战车 (The Chariot)",
    "力量 (Strength)",
    "隐士 (The Hermit)",
    "命运之轮 (Wheel of Fortune)",
    "正义 (Justice)",
    "倒吊人 (The Hanged Man)",
    "死神 (Death)",
    "节制 (Temperance)",
    "恶魔 (The Devil)",
    "高塔 (The Tower)",
    "星星 (The Star)",
    "月亮 (The Moon)",
    "太阳 (The Sun)",
    "审判 (Judgement)",
    "世界 (The World)",
]


def draw_tarot_card():
    card_name = random.choice(MAJOR_ARCANA_CARDS)
    orientation = random.choice(["正位", "逆位"])
    return f"{orientation} - {card_name}"


def welcome_and_get_input():
    print("\n" + "=" * 60)
    print("🌸 欢迎来到花语仙子的神秘花园 🌸")
    print("在这里，我们将通过塔罗的智慧，为你解读内心的低语。")
    print("=" * 60)

    while True:
        user_nickname = input("✨ 首先，请告诉我你的昵称： ").strip()
        if user_nickname:
            break
        else:
            print("❗ 昵称不能为空哦，请重新输入。")

    print(f"\n你好，{user_nickname}！很高兴认识你。")
    while True:
        user_question = input(
            "🔮 现在，请在心中默念你的愿望或问题，然后在这里写下来： "
        ).strip()
        if user_question:
            break
        else:
            print("❗ 请输入你的愿望或问题，这样仙子的指引会更准确哦。")

    return user_nickname, user_question


# ==============================================================================
# 主执行流程
# ==============================================================================
if __name__ == "__main__":
    # --- 0. 选择并加载工作流 ---
    workflow_choice = input("请选择报告版本 (1: 标准版, 2: 豪华版) [默认1]: ").strip()
    workflow_name = "deluxe" if workflow_choice == "2" else "standard"

    common_args = {
        "generate_response_func": generate_response,
        "clean_func": clean_llm_output,
        "llm_client": local_client,
        "config": config,
    }
    all_plugins = load_plugins_from_config(workflow_name, common_args)

    if not all_plugins:
        print("❗ 未找到任何插件，程序无法继续。请检查 'workflows' 文件夹和配置文件。")
        exit()

    # --- 1. 获取用户输入 ---
    user_nickname, user_question = welcome_and_get_input()
    tarot_card = draw_tarot_card()

    # --- 2. 准备共享数据 ---
    user_data = {
        "nickname": user_nickname,
        "question": user_question,
        "tarot_card": tarot_card,
    }

    print("\n请静下心来，花语仙子正在为你连接宇宙的能量...")
    time.sleep(1)
    print("...")
    time.sleep(1)
    print(f"✨ 命运之牌已经揭示！你抽到的牌是：【{tarot_card}】")

    print("\n" + "=" * 60)
    print(
        f"🚀 开始为用户 '{user_nickname}' 生成【{workflow_name.capitalize()}版】报告..."
    )
    print("=" * 60)

    start_time = time.time()

    # --- 3. 按顺序执行插件并发布事件 ---
    report_content_parts = []
    for plugin in all_plugins:
        try:
            print(
                f"\n--- [插件执行] 正在运行: {plugin.PLUGIN_TITLE} (顺序: {plugin.PLUGIN_ORDER}) ---"
            )
            content_part = plugin.generate_content(user_data)

            if content_part and content_part.strip():
                report_content_parts.append(content_part)
                # 发布事件，通知所有订阅者，有一个内容块生成了
                # 能量图谱等插件会接收到这个事件
                event_bus.publish("content_part_generated", content=content_part)
        except Exception as e:
            print(f"!!! 插件 '{plugin.PLUGIN_TITLE}' 执行出错: {e}")
            traceback.print_exc()
            report_content_parts.append(
                f"### **⚠️ {plugin.PLUGIN_TITLE} 模块生成失败**\n\n> 错误详情: {e}"
            )

    # --- 4. 最终拼接和保存 ---
    final_report_content = "\n\n---\n\n".join(report_content_parts)

    report_dir = "generated_reports"
    os.makedirs(report_dir, exist_ok=True)
    timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    file_name = f"PLUGIN_report_{user_nickname}_{workflow_name}_{timestamp}.md"
    file_path = os.path.join(report_dir, file_name)

    try:
        with open(file_path, "w", encoding="utf-8") as f:
            f.write(final_report_content)
        print(f"\n✅ 插件化报告生成成功！已保存至：{file_path}")
    except Exception as e:
        print(f"!!! Error saving report to file: {e}")

    end_time = time.time()
    duration = end_time - start_time
    print(f"\n🎉 报告生成流程结束！总耗时: {duration:.2f} 秒。")
