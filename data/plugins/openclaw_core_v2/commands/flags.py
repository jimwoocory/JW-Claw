
from astrbot.api.event import AstrMessageEvent, filter
from ..core import get_feature_status, enable_feature, disable_feature


class FlagCommands:
    def __init__(self, plugin):
        self.plugin = plugin

    @filter.command("oc_flags")
    async def show_feature_flags(self, event: AstrMessageEvent):
        try:
            status = get_feature_status()
            lines = ["功能标志状态", ""]
            for flag, enabled in status.items():
                icon = "✅" if enabled else "❌"
                lines.append(f"{icon} {flag}: {'启用' if enabled else '禁用'}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取功能标志失败: {e}")

    @filter.command("oc_flags_enable")
    async def enable_feature_flag(self, event: AstrMessageEvent):
        flag_name = event.message_str.strip()
        if not flag_name:
            yield event.plain_result("请指定要启用的功能标志，例如: /oc_flags_enable RAGFLOW")
            return
        try:
            enable_feature(flag_name)
            yield event.plain_result(f"✅ 已启用功能: {flag_name}")
        except Exception as e:
            yield event.plain_result(f"启用失败: {e}")

    @filter.command("oc_flags_disable")
    async def disable_feature_flag(self, event: AstrMessageEvent):
        flag_name = event.message_str.strip()
        if not flag_name:
            yield event.plain_result("请指定要禁用的功能标志，例如: /oc_flags_disable RAGFLOW")
            return
        try:
            disable_feature(flag_name)
            yield event.plain_result(f"✅ 已禁用功能: {flag_name}")
        except Exception as e:
            yield event.plain_result(f"禁用失败: {e}")

