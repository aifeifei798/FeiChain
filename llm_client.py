# llm_client.py

import openai
import tiktoken
import config

# --- 1. 初始化 API 客户端 ---
local_client = openai.OpenAI(
    base_url=config.LOCAL_BASE_URL, api_key=config.LOCAL_API_KEY
)
nvidia_client = openai.OpenAI(
    base_url=config.NVIDIA_BASE_URL, api_key=config.NVIDIA_API_KEY
)


# --- 2. Token 计算辅助函数 ---
def estimate_tokens(text: str) -> int:
    """使用 tiktoken 估算文本的 token 数量。"""
    try:
        encoding = tiktoken.get_encoding("cl100k_base")
        return len(encoding.encode(text))
    except Exception:
        return len(text) // 3


# --- 3. 核心生成函数 (升级版) ---
def generate_response(
    prompt_template: str,
    client_instance: openai.OpenAI,
    model_name: str,
    model_max_context: int,
    max_tokens: int = 4096,
    **kwargs,
) -> str:
    """
    通用函数，用于调用模型生成响应。
    动态计算并调整 max_tokens 以避免上下文溢出。
    """
    try:
        filled_prompt = prompt_template.format(**kwargs)
    except KeyError as e:
        return f"Error: Prompt formatting failed. Missing key: {e}. Check if all variables are provided."
    except IndexError as e:
        return f"Error: Prompt formatting failed. {e}. Check for unnamed {{}} placeholders in the prompt."

    client_name = "Local" if client_instance == local_client else "NVIDIA"

    print(f"\n--- Calling Model: {model_name} (Client: {client_name}) ---")

    input_tokens = estimate_tokens(filled_prompt)
    safety_buffer = 256

    if input_tokens + safety_buffer >= model_max_context:
        error_msg = f"!!! FATAL ERROR: Input prompt is too long ({input_tokens} tokens) for the model's max context ({model_max_context} tokens)."
        print(error_msg)
        return error_msg

    available_for_completion = model_max_context - input_tokens - safety_buffer
    final_max_tokens = min(max_tokens, available_for_completion)

    print(
        f"--- Token Info: Input ~{input_tokens}, Available for completion ~{available_for_completion}, Final max_tokens {final_max_tokens} ---"
    )

    try:
        completion = client_instance.chat.completions.create(
            model=model_name,
            messages=[{"role": "user", "content": filled_prompt}],
            temperature=0.7,
            top_p=0.9,
            max_tokens=final_max_tokens,
            stream=False,
        )
        response_content = completion.choices[0].message.content
        print(f"--- Response received (length: {len(response_content)}) ---")
        return response_content
    except Exception as e:
        print(f"!!! Error calling model {model_name} on {client_name} client: {e}")
        return f"Error: Model call failed for {model_name}. Details: {e}"
