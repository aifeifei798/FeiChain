# event_bus.py

from collections import defaultdict


class EventBus:
    """
    一个简单的事件总线，用于实现发布-订阅模式。
    """

    def __init__(self):
        self.subscribers = defaultdict(list)
        print("--- [EventBus] 事件总线已初始化 ---")

    def subscribe(self, event_type: str, callback):
        """
        一个插件（或任何对象）订阅一个特定类型的事件。
        """
        self.subscribers[event_type].append(callback)
        subscriber_name = getattr(callback.__self__, "PLUGIN_TITLE", "未知订阅者")
        print(f"--- [EventBus] '{subscriber_name}' 订阅了 '{event_type}' 事件 ---")

    def publish(self, event_type: str, *args, **kwargs):
        """
        发布一个事件，并通知所有订阅了该事件的回调函数。
        """
        print(f"--- [EventBus] 正在发布事件: '{event_type}' ---")
        if event_type not in self.subscribers:
            print(f"--- [EventBus] 事件 '{event_type}' 无订阅者。")
            return

        for callback in self.subscribers[event_type]:
            try:
                callback(*args, **kwargs)
            except Exception as e:
                subscriber_name = getattr(
                    callback.__self__, "PLUGIN_TITLE", "未知订阅者"
                )
                print(f"!!! [EventBus] 执行 '{subscriber_name}' 的回调时出错: {e}")


# 创建一个全局唯一的事件总线实例，方便所有模块导入和使用
event_bus = EventBus()
