# config.py

import os
from dotenv import load_dotenv

# 从 .env 文件加载环境变量
load_dotenv()

# --- 1. 配置 API 客户端信息 ---

# 本地模型服务器 (LM Studio)
LOCAL_BASE_URL = "http://127.0.0.1:1234/v1"
LOCAL_API_KEY = "lm-studio"

# NVIDIA Inference API 客户端 (在此方案中为备用)
NVIDIA_BASE_URL = "https://integrate.api.nvidia.com/v1"
# 从环境变量中安全地获取 NVIDIA API Key
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")

if not NVIDIA_API_KEY or "你的真实" in NVIDIA_API_KEY:
    print("提示：NVIDIA_API_KEY 未设置。由于当前流程完全本地化，此项为可选。")

# --- 2. 定义模型名称和上下文长度 ---
LOCAL_MODEL_NAME = "darkidel-star-1.0"  # 或你正在使用的任何本地模型
# 为本地模型设置一个合理的、保守的上下文长度
LOCAL_MODEL_MAX_CONTEXT = 8192

# NVIDIA 模型配置 (备用)
NVIDIA_MODEL_NAME = "nvidia/llama-3.3-nemotron-super-49b-v1"
NVIDIA_MODEL_MAX_CONTEXT = 131072
