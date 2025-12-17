# FeiChain 🚀

**Build Your Own LLM Workflows with Simplicity and Full Control.**

[![License](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)
[![Python Version](https://img.shields.io/badge/python-3.9+-brightgreen.svg)](https://www.python.org/)

**FeiChain** is a lightweight, plugin-driven, and workflow-orchestration framework designed for building complex, multi-step applications powered by Large Language Models (LLMs). It was born out of the need for a "white-box" solution that offers developers full control, transparency, and ease of customization, drawing inspiration from the modular design of frameworks like LangChain but with a focus on simplicity and directness.

With FeiChain, you are not just a user of a framework; you are the architect of your own AI production line.

## Core Concepts

FeiChain's architecture is simple, yet powerful. It revolves around a few key concepts:

*   **🧩 Plugins**: The atomic units of work. Each plugin is a self-contained Python class responsible for a single task, such as calling an LLM to generate text, processing data, or interacting with an API. This makes your logic modular, reusable, and easy to test.

*   **📜 Workflows**: The heart of orchestration. Workflows are defined in simple `YAML` files, where you declare which plugins to use, in what order they should execute, and what parameters they should receive. This allows you to dynamically create and modify complex execution chains without changing any Python code.

*   **⚙️ Orchestrator (`main.py`)**: The engine that brings everything to life. It reads a chosen workflow, loads the corresponding plugins, injects necessary dependencies, and executes them in the specified order.

*   **📡 Event Bus**: An advanced, decoupled communication system. Plugins can publish events (e.g., "content part generated"), and other plugins can subscribe to these events to perform actions, enabling complex, non-linear interactions without direct dependencies.

## Why Choose FeiChain?

| Feature | FeiChain | Traditional Large Frameworks |
| :--- | :--- | :--- |
| **Transparency** | **White-Box**. You own and see every line of the core logic. Debugging is straightforward. | **Black-Box**. Complex internal abstractions can make debugging difficult and unpredictable. |
| **Control** | **Full Control**. Easily modify any part of the execution flow to fit your exact needs. | **Limited Control**. Customization is often constrained by the framework's design. |
| **Lightweight** | **Minimalist**. No unnecessary dependencies or bloat. Your app is as lean as your plugins. | **Heavy**. Often comes with a large dependency tree and features you may never use. |
| **Flexibility** | **Infinitely Flexible**. The plugin and workflow system allows for any imaginable logic flow. | **Opinionated**. May enforce specific patterns that don't suit every use case. |

## Getting Started

Follow these steps to get your first FeiChain application running.

### 1. Prerequisites

*   Python 3.10+
*   An LLM service (local or API-based)

### 2. Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/your-username/FeiChain.git
    cd FeiChain
    ```

2.  Create and activate a virtual environment (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  Install the required dependencies. Create a `requirements.txt` file with the following content:
    ```
    pyyaml
    # Add other dependencies your plugins might need, e.g.:
    # torch
    # transformers
    # requests
    ```
    Then run:
    ```bash
    pip install -r requirements.txt
    ```

### 3. Project Structure

Your project should be organized as follows:

```
FeiChain/
├── plugins/
│   ├── __init__.py
│   ├── base_plugin.py         # Abstract base class for all plugins
│   └── text_generation.py     # Example: A plugin for generating text
├── workflows/
│   ├── standard.yaml          # A basic report generation workflow
│   └── deluxe.yaml            # A more complex workflow
├── generated_reports/         # Output directory for generated files
├── main.py                    # The main orchestrator script
├── config.py                  # Configuration (API keys, model paths)
├── llm_client.py              # Logic for interacting with LLMs
├── event_bus.py               # The global event bus
└── requirements.txt
```

### 4. How to Create a Plugin

Creating a plugin is easy. Simply create a new file in the `plugins/` directory and define a class that inherits from a base plugin class.

**Example: `plugins/greeting_plugin.py`**

```python
# In plugins/base_plugin.py, you should have a base class
class BasePlugin:
    PLUGIN_TITLE = "Base Plugin"
    PLUGIN_ORDER = 999

    def __init__(self, common_args):
        self.common_args = common_args
        # You can access shared components here, e.g., self.llm_client

    def set_params(self, params):
        self.params = params

    def generate_content(self, user_data):
        raise NotImplementedError

# Now, create your specific plugin
from .base_plugin import BasePlugin

class GreetingPlugin(BasePlugin):
    PLUGIN_TITLE = "个性化问候语"

    def generate_content(self, user_data):
        nickname = user_data.get("nickname", "朋友")
        question = user_data.get("question", "你的问题")
        
        header = f"# 你好, {nickname}！\n\n"
        header += f"你正在探索关于 **'{question}'** 的智慧。花语仙子将为你揭示命运的指引。"
        
        return header
```

### 5. How to Define a Workflow

Define your execution chain in a `.yaml` file inside the `workflows/` directory.

**Example: `workflows/standard.yaml`**

```yaml
# This workflow defines a simple, two-step report generation process.

- name: greeting_plugin.GreetingPlugin  # Module path and Class name
  enabled: true
  order: 10                          # Lower numbers execute first
  params:                            # Optional parameters for this plugin instance
    # No params needed for this simple plugin

- name: tarot_reading_plugin.TarotReadingPlugin
  enabled: true
  order: 20
  params:
    model: "gpt-oss-20b-unsloth-bnb-4bit"
    interpretation_style: "inspirational"

- name: final_summary_plugin.FinalSummaryPlugin
  enabled: false # This plugin will be skipped
  order: 30
```

### 6. Run It!

Execute the main script from your terminal. The orchestrator will prompt you to choose a workflow.

```bash
python main.py
```

The script will then load and run the plugins defined in your chosen workflow, and the final output will be saved in the `generated_reports/` directory.

## License

This project is licensed under the **Apache 2.0 License**. See the [LICENSE](LICENSE) file for details. You are free to use, modify, and distribute this software for any purpose, including commercial use, under the terms of the license.

## Contributing

Contributions are welcome! If you have ideas for new features, improvements, or bug fixes, feel free to open an issue or submit a pull request.
