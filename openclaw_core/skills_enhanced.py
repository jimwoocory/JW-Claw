
"""
Skill 系统增强 - 更标准化的 Skill 定义和执行

基于 Claude Code 的 Skill 系统，参考：claude-code/src/skills/

功能：
- Skill 提示模板
- Skill 目录和发现
- 从 MCP 服务器创建 Skill
"""

from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum
import json


class SkillType(Enum):
    """Skill 类型"""
    BUILTIN = "builtin"
    CUSTOM = "custom"
    MCP = "mcp"


@dataclass
class SkillPromptTemplate:
    """Skill 提示模板"""
    name: str
    template: str
    variables: List[str] = field(default_factory=list)

    def render(self, variables: Dict[str, Any]) -&gt; str:
        """渲染模板"""
        result = self.template
        for var, value in variables.items():
            result = result.replace(f"{{{var}}}", str(value))
        return result


@dataclass
class SkillMetadata:
    """Skill 元数据"""
    name: str
    description: str
    version: str = "0.1.0"
    author: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)


class Skill:
    """增强版 Skill"""

    def __init__(self, metadata: SkillMetadata, execute: Callable):
        self.metadata = metadata
        self.execute = execute
        self.type = SkillType.CUSTOM
        self.prompt_templates: Dict[str, SkillPromptTemplate] = {}
        self._is_loaded: bool = False

    def add_prompt_template(self, template: SkillPromptTemplate):
        """添加提示模板"""
        self.prompt_templates[template.name] = template

    def get_prompt_template(self, name: str) -&gt; Optional[SkillPromptTemplate]:
        """获取提示模板"""
        return self.prompt_templates.get(name)

    def render_prompt(self, template_name: str, variables: Dict[str, Any]) -&gt; Optional[str]:
        """渲染提示模板"""
        template = self.get_prompt_template(template_name)
        if template:
            return template.render(variables)
        return None


class SkillRegistry:
    """Skill 注册表"""

    def __init__(self):
        self.skills: Dict[str, Skill] = {}
        self._categories: Dict[str, List[str]] = {}
        self._tags: Dict[str, List[str]] = {}

    def register(self, skill: Skill):
        """注册 Skill"""
        self.skills[skill.metadata.name] = skill

        for category in skill.metadata.categories:
            if category not in self._categories:
                self._categories[category] = []
            self._categories[category].append(skill.metadata.name)

        for tag in skill.metadata.tags:
            if tag not in self._tags:
                self._tags[tag] = []
            self._tags[tag].append(skill.metadata.name)

    def unregister(self, skill_name: str):
        """注销 Skill"""
        if skill_name in self.skills:
            skill = self.skills[skill_name]

            for category in skill.metadata.categories:
                if category in self._categories:
                    if skill_name in self._categories[category]:
                        self._categories[category].remove(skill_name)

            for tag in skill.metadata.tags:
                if tag in self._tags:
                    if skill_name in self._tags[tag]:
                        self._tags[tag].remove(skill_name)

            del self.skills[skill_name]

    def get(self, skill_name: str) -&gt; Optional[Skill]:
        """获取 Skill"""
        return self.skills.get(skill_name)

    def list(
        self,
        category: Optional[str] = None,
        tag: Optional[str] = None,
        skill_type: Optional[SkillType] = None
    ) -&gt; List[Skill]:
        """
        列出 Skills

        Args:
            category: 按类别过滤
            tag: 按标签过滤
            skill_type: 按类型过滤

        Returns:
            List[Skill]: Skill 列表
        """
        skills = list(self.skills.values())

        if category and category in self._categories:
            skill_names = self._categories[category]
            skills = [s for s in skills if s.metadata.name in skill_names]

        if tag and tag in self._tags:
            skill_names = self._tags[tag]
            skills = [s for s in skills if s.metadata.name in skill_names]

        if skill_type:
            skills = [s for s in skills if s.type == skill_type]

        return sorted(skills, key=lambda s: s.metadata.name)

    def get_categories(self) -&gt; List[str]:
        """获取所有类别"""
        return sorted(self._categories.keys())

    def get_tags(self) -&gt; List[str]:
        """获取所有标签"""
        return sorted(self._tags.keys())


class MCPSkillBuilder:
    """MCP Skill 构建器 - 从 MCP 服务器创建 Skill"""

    def __init__(self):
        self._mcp_tools: Dict[str, Dict[str, Any]] = {}

    def register_mcp_tool(self, tool_name: str, tool_info: Dict[str, Any]):
        """注册 MCP 工具"""
        self._mcp_tools[tool_name] = tool_info

    def build_skill_from_mcp_tool(
        self,
        tool_name: str,
        skill_name: Optional[str] = None
    ) -&gt; Optional[Skill]:
        """
        从 MCP 工具构建 Skill

        Args:
            tool_name: MCP 工具名称
            skill_name: Skill 名称（可选）

        Returns:
            Optional[Skill]: 构建的 Skill
        """
        if tool_name not in self._mcp_tools:
            return None

        tool_info = self._mcp_tools[tool_name]
        name = skill_name or f"mcp_{tool_name}"

        async def execute_skill(params: Dict[str, Any]) -&gt; Any:
            """执行 Skill"""
            return {"tool": tool_name, "params": params}

        metadata = SkillMetadata(
            name=name,
            description=f"Skill built from MCP tool: {tool_name}",
            tags=["mcp", "auto-generated"],
            categories=["mcp"]
        )

        skill = Skill(metadata, execute_skill)
        skill.type = SkillType.MCP

        return skill


# 内置 Skill 提示模板
DEFAULT_PROMPT_TEMPLATES = [
    SkillPromptTemplate(
        name="analysis",
        template="Please analyze the following: {input}",
        variables=["input"]
    ),
    SkillPromptTemplate(
        name="review",
        template="Please review this code:\n{code}",
        variables=["code"]
    ),
    SkillPromptTemplate(
        name="explain",
        template="Please explain: {topic}",
        variables=["topic"]
    ),
]


__all__ = [
    "SkillType",
    "SkillPromptTemplate",
    "SkillMetadata",
    "Skill",
    "SkillRegistry",
    "MCPSkillBuilder",
]

