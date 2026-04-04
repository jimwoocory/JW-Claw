
"""
TypeScript UI 增强 - 参考 Claude Code 的 React + Ink

基于 Claude Code 的 UI 系统，参考：claude-code/src/ink/、claude-code/src/components/

功能：
- 终端 UI 组件库
- 主题系统
- 实时渲染
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import threading
import sys


class ThemeMode(Enum):
    """主题模式"""
    LIGHT = "light"
    DARK = "dark"
    AUTO = "auto"


@dataclass
class Theme:
    """主题"""
    name: str
    mode: ThemeMode = ThemeMode.DARK
    colors: Dict[str, str] = field(default_factory=dict)


class UIComponent:
    """UI 组件基类"""

    def __init__(self):
        self.children: List["UIComponent"] = []
        self.props: Dict[str, Any] = {}

    def add_child(self, child: "UIComponent"):
        """添加子组件"""
        self.children.append(child)

    def remove_child(self, child: "UIComponent"):
        """移除子组件"""
        if child in self.children:
            self.children.remove(child)

    def render(self) -&gt; str:
        """渲染组件（子类实现）"""
        raise NotImplementedError


class Text(UIComponent):
    """文本组件"""

    def __init__(self, content: str, color: str = None):
        super().__init__()
        self.content = content
        self.color = color

    def render(self) -&gt; str:
        if self.color:
            return f"[{self.color}]{self.content}[/{self.color}]"
        return self.content


class Box(UIComponent):
    """盒子组件（布局容器）"""

    def __init__(self, width: int = None, height: int = None, border: bool = False):
        super().__init__()
        self.width = width
        self.height = height
        self.border = border

    def render(self) -&gt; str:
        lines = []
        for child in self.children:
            lines.append(child.render())
        return "\n".join(lines)


class Button(UIComponent):
    """按钮组件"""

    def __init__(self, label: str, on_click: Callable = None):
        super().__init__()
        self.label = label
        self.on_click = on_click

    def click(self):
        """点击按钮"""
        if self.on_click:
            self.on_click()

    def render(self) -&gt; str:
        return f"[ {self.label} ]"


class Input(UIComponent):
    """输入组件"""

    def __init__(self, placeholder: str = "", value: str = ""):
        super().__init__()
        self.placeholder = placeholder
        self.value = value

    def render(self) -&gt; str:
        if self.value:
            return f"&gt; {self.value}"
        elif self.placeholder:
            return f"&gt; [gray]{self.placeholder}[/gray]"
        return "&gt; "


class StatusBar(UIComponent):
    """状态栏组件"""

    def __init__(self):
        super().__init__()
        self.left_items: List[str] = []
        self.right_items: List[str] = []

    def set_left(self, items: List[str]):
        """设置左侧项目"""
        self.left_items = items

    def set_right(self, items: List[str]):
        """设置右侧项目"""
        self.right_items = items

    def render(self) -&gt; str:
        left_str = "  ".join(self.left_items)
        right_str = "  ".join(self.right_items)
        return f"{left_str}{' ' * (80 - len(left_str) - len(right_str))}{right_str}"


class ProgressBar(UIComponent):
    """进度条组件"""

    def __init__(self, progress: float = 0.0, width: int = 40):
        super().__init__()
        self.progress = progress
        self.width = width

    def set_progress(self, progress: float):
        """设置进度"""
        self.progress = max(0.0, min(1.0, progress))

    def render(self) -&gt; str:
        filled = int(self.progress * self.width)
        empty = self.width - filled
        return f"[{'█' * filled}{'░' * empty}] {int(self.progress * 100)}%"


class UIManager:
    """UI 管理器"""

    def __init__(self):
        self.root: Optional[UIComponent] = None
        self.theme: Theme = Theme(name="default", mode=ThemeMode.DARK)
        self._running: bool = False
        self._render_thread: Optional[threading.Thread] = None
        self._components: Dict[str, UIComponent] = {}

    def set_theme(self, theme: Theme):
        """设置主题"""
        self.theme = theme

    def set_root(self, component: UIComponent):
        """设置根组件"""
        self.root = component

    def register_component(self, name: str, component: UIComponent):
        """注册组件"""
        self._components[name] = component

    def get_component(self, name: str) -&gt; Optional[UIComponent]:
        """获取组件"""
        return self._components.get(name)

    def render(self) -&gt; str:
        """渲染整个 UI"""
        if not self.root:
            return ""
        return self.root.render()

    def clear_screen(self):
        """清屏"""
        print("\033[H\033[J", end="")

    def update(self):
        """更新 UI"""
        self.clear_screen()
        print(self.render())

    def start(self):
        """启动 UI"""
        self._running = True
        self.update()

    def stop(self):
        """停止 UI"""
        self._running = False


# 内置主题
DEFAULT_THEME = Theme(
    name="default",
    mode=ThemeMode.DARK,
    colors={
        "text": "#ffffff",
        "background": "#1a1a2e",
        "primary": "#0f3460",
        "secondary": "#16213e",
        "accent": "#e94560",
        "success": "#4ade80",
        "warning": "#fbbf24",
        "error": "#ef4444",
    }
)

LIGHT_THEME = Theme(
    name="light",
    mode=ThemeMode.LIGHT,
    colors={
        "text": "#1a1a2e",
        "background": "#ffffff",
        "primary": "#e94560",
        "secondary": "#f1f5f9",
        "accent": "#0f3460",
        "success": "#22c55e",
        "warning": "#eab308",
        "error": "#dc2626",
    }
)


__all__ = [
    "ThemeMode",
    "Theme",
    "UIComponent",
    "Text",
    "Box",
    "Button",
    "Input",
    "StatusBar",
    "ProgressBar",
    "UIManager",
    "DEFAULT_THEME",
    "LIGHT_THEME",
]

