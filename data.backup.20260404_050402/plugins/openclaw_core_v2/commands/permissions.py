
from astrbot.api.event import AstrMessageEvent, filter
from ..core import PermissionMode


class PermissionCommands:
    def __init__(self, plugin):
        self.plugin = plugin

    @filter.command("oc_perms")
    async def show_permissions(self, event: AstrMessageEvent):
        try:
            rules = self.plugin.permission_manager.get_rules()
            mode = self.plugin.permission_manager.mode
            lines = [f"权限规则 (模式: {mode.value})", ""]
            if not rules:
                lines.append("暂无权限规则")
            else:
                for i, rule in enumerate(rules, 1):
                    icon = "✅" if rule.allow else "❌"
                    lines.append(f"{i}. {icon} {rule.pattern}")
            yield event.plain_result("\n".join(lines))
        except Exception as e:
            yield event.plain_result(f"获取权限规则失败: {e}")

    @filter.command("oc_perms_add")
    async def add_permission_rule(self, event: AstrMessageEvent):
        parts = event.message_str.strip().rsplit(maxsplit=1)
        if len(parts) != 2:
            yield event.plain_result("使用格式: /oc_perms_add &lt;pattern&gt; &lt;allow/deny&gt;")
            return
        pattern, action = parts
        allow = action.lower() in ["allow", "true", "1", "yes"]
        try:
            self.plugin.permission_manager.add_rule(pattern, allow)
            icon = "✅" if allow else "❌"
            yield event.plain_result(f"{icon} 已添加权限规则: {pattern}")
        except Exception as e:
            yield event.plain_result(f"添加权限规则失败: {e}")

    @filter.command("oc_perms_mode")
    async def set_permission_mode(self, event: AstrMessageEvent):
        mode_str = event.message_str.strip().lower()
        mode_map = {
            "default": PermissionMode.DEFAULT,
            "plan": PermissionMode.PLAN,
            "bypass": PermissionMode.BYPASS,
            "auto": PermissionMode.AUTO,
        }
        if mode_str not in mode_map:
            yield event.plain_result("可用模式: default, plan, bypass, auto")
            return
        try:
            self.plugin.permission_manager.set_mode(mode_map[mode_str])
            yield event.plain_result(f"✅ 已设置权限模式: {mode_str}")
        except Exception as e:
            yield event.plain_result(f"设置权限模式失败: {e}")

