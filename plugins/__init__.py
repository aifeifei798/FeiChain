# plugins/__init__.py


class BasePlugin:
    # 插件的唯一标识名
    PLUGIN_NAME = "base_plugin"
    # 插件在报告中显示的标题
    PLUGIN_TITLE = "基础插件"
    # 插件的执行顺序，数字越小越先执行
    PLUGIN_ORDER = 999

    def __init__(self, common_args):
        """
        初始化插件。
        :param common_args: 一个包含通用参数的字典，如 llm_clients, configs 等。
        """
        self.common_args = common_args

    def set_params(self, params: dict):
        """一个可选的方法，用于接收来自工作流配置的独立参数"""
        pass

    def generate_content(self, user_data: dict) -> str:
        """
        生成该插件负责的报告内容。
        :param user_data: 一个包含用户相关信息的字典。
        :return: 格式化好的Markdown字符串。
        """
        raise NotImplementedError("每个插件都必须实现 generate_content 方法")
