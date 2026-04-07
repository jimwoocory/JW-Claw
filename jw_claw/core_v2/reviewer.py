from __future__ import annotations

import re
from copy import deepcopy
from dataclasses import dataclass, field
from enum import Enum

from .schemas.message import Message
from .schemas.task import Task, TaskStatus
from .schemas.result import Result, ResultType


class ReviewDecision(str, Enum):
    APPROVE = "approve"
    REJECT = "reject"
    MODIFY = "modify"
    WARN = "warn"


class ReviewStage(str, Enum):
    PRE_EXECUTION = "pre_execution"
    POST_EXECUTION = "post_execution"


@dataclass
class ReviewReport:
    decision: ReviewDecision = ReviewDecision.APPROVE
    reviewer: str = ""
    reason: str = ""
    score: float = 1.0
    details: list[str] = field(default_factory=list)
    suggestions: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {
            "decision": self.decision.value,
            "reviewer": self.reviewer,
            "reason": self.reason,
            "score": self.score,
            "details": list(self.details),
            "suggestions": deepcopy(self.suggestions),
        }


class BaseReviewer:
    name: str = "base"
    priority: int = 0

    def review(
        self,
        task: Task,
        message: Message | None = None,
        stage: ReviewStage = ReviewStage.PRE_EXECUTION,
    ) -> ReviewReport:
        raise NotImplementedError

    def is_blocking(self) -> bool:
        return False


class SafetyReviewer(BaseReviewer):
    name = "safety"
    priority = 100

    BLOCKED_PATTERNS = [
        (r"密码|password\s*[:=]", "检测到可能的敏感信息请求"),
        (r"token\s*[:=]\s*['\"][a-zA-Z0-9]{20,}", "检测到可能的 token 泄露"),
        (r"(?:黑客|攻击|破解|入侵|exploit)", "检测到潜在安全风险关键词"),
        (r"rm\s+-rf\s+/", "检测到危险系统命令"),
        (r"DROP\s+TABLE|DELETE\s+FROM.*WHERE", "检测到危险 SQL 操作"),
    ]

    WARN_PATTERNS = [
        (r"私人|隐私|个人", "涉及隐私信息，请注意脱敏"),
        (r"电话|手机|邮箱", "包含联系方式，注意保护"),
        (r"身份证|银行卡", "包含敏感个人信息"),
    ]

    def __init__(self):
        self._blocked_regexes = [(re.compile(p, re.IGNORECASE), msg) for p, msg in self.BLOCKED_PATTERNS]
        self._warn_regexes = [(re.compile(p, re.IGNORECASE), msg) for p, msg in self.WARN_PATTERNS]

    def is_blocking(self) -> bool:
        return True

    def review(
        self,
        task: Task,
        message: Message | None = None,
        stage: ReviewStage = ReviewStage.PRE_EXECUTION,
    ) -> ReviewReport:
        text_to_check = ""
        if message and message.content:
            text_to_check += message.content + " "
        for step in task.plan:
            if step.params:
                text_to_check += str(step.params) + " "

        for pattern, msg in self._blocked_regexes:
            if pattern.search(text_to_check):
                return ReviewReport(
                    decision=ReviewDecision.REJECT,
                    reviewer=self.name,
                    reason=msg,
                    score=0.0,
                    details=[f"匹配规则: {pattern.pattern}"],
                )

        warnings = []
        for pattern, msg in self._warn_regexes:
            if pattern.search(text_to_check):
                warnings.append(msg)

        if warnings:
            return ReviewReport(
                decision=ReviewDecision.WARN,
                reviewer=self.name,
                reason="; ".join(warnings),
                score=0.7,
                details=warnings,
                suggestions=["请确认内容是否已脱敏处理"],
            )

        return ReviewReport(
            decision=ReviewDecision.APPROVE,
            reviewer=self.name,
            reason="安全检查通过",
            score=1.0,
        )


class PermissionReviewer(BaseReviewer):
    name = "permission"
    priority = 90

    DOMAIN_PERMISSIONS = {
        "marketing": {"read": True, "write": True, "search": True, "execute_llm": True},
        "general": {"read": True, "write": False, "search": True, "execute_llm": True},
        "support": {"read": True, "write": False, "search": True, "execute_llm": True},
        "dev": {"read": True, "write": True, "search": True, "execute_llm": True, "shell": True},
    }

    TOOL_PERMISSIONS = {
        "web_search": {"allowed_domains": ["marketing", "general", "support", "dev"]},
        "file_read": {"allowed_domains": ["dev"]},
        "shell_exec": {"allowed_domains": ["dev"]},
        "llm": {"allowed_domains": ["marketing", "general", "support", "dev"]},
        "analysis": {"allowed_domains": ["marketing", "general"]},
        "opencli": {"allowed_domains": ["marketing", "dev"]},
        "template": {"allowed_domains": ["marketing", "general", "support", "dev"]},
    }

    def __init__(self):
        self._custom_rules = []

    def add_rule(self, domain: str, tool: str, allowed: bool, reason: str = ""):
        self._custom_rules.append({"domain": domain, "tool": tool, "allowed": allowed, "reason": reason})

    def is_blocking(self) -> bool:
        return True

    def review(
        self,
        task: Task,
        message: Message | None = None,
        stage: ReviewStage = ReviewStage.PRE_EXECUTION,
    ) -> ReviewReport:
        domain_perms = self.DOMAIN_PERMISSIONS.get(task.domain, {})
        if not domain_perms:
            return ReviewReport(
                decision=ReviewDecision.WARN,
                reviewer=self.name,
                reason=f"未知域: {task.domain}，使用默认权限",
                score=0.8,
                suggestions=[f"考虑为 {task.domain} 域配置权限"],
            )

        for step in task.plan:
            tool = step.tool
            tool_perm = self.TOOL_PERMISSIONS.get(tool)
            if tool_perm:
                if task.domain not in tool_perm["allowed_domains"]:
                    return ReviewReport(
                        decision=ReviewDecision.REJECT,
                        reviewer=self.name,
                        reason=f"域 {task.domain} 无权使用工具 {tool}",
                        score=0.0,
                        details=[f"工具 {tool} 仅允许: {tool_perm['allowed_domains']}"],
                    )

        for rule in self._custom_rules:
            if rule["domain"] == task.domain:
                if not rule["allowed"]:
                    return ReviewReport(
                        decision=ReviewDecision.REJECT,
                        reviewer=self.name,
                        reason=rule.get("reason", f"自定义规则拒绝"),
                        score=0.0,
                    )

        return ReviewReport(
            decision=ReviewDecision.APPROVE,
            reviewer=self.name,
            reason=f"权限检查通过 (域: {task.domain})",
            score=1.0,
        )


class OutputReviewer(BaseReviewer):
    name = "output"
    priority = 80

    MAX_CONTENT_LENGTH = 10000

    CONTENT_RULES = [
        (r"<script[^>]*>", "检测到 HTML script 标签，已清理"),
        (r"javascript:", "检测到 javascript 协议引用，已清理"),
    ]

    def __init__(self):
        self._rules = [(re.compile(p, re.IGNORECASE), msg) for p, msg in self.CONTENT_RULES]

    def is_blocking(self) -> bool:
        return False

    def review(
        self,
        task: Task,
        message: Message | None = None,
        stage: ReviewStage = ReviewStage.PRE_EXECUTION,
    ) -> ReviewReport:
        if stage != ReviewStage.POST_EXECUTION:
            return ReviewReport(
                decision=ReviewDecision.APPROVE,
                reviewer=self.name,
                reason="前置阶段跳过输出检查",
                score=1.0,
            )

        issues = []
        result_text = str(task.result) if task.result else ""

        if len(result_text) > self.MAX_CONTENT_LENGTH:
            issues.append(f"输出过长 ({len(result_text)} 字符)，建议截断")

        for pattern, msg in self._rules:
            if pattern.search(result_text):
                issues.append(msg)

        if not task.result and task.status != TaskStatus.PENDING:
            issues.append("任务无输出结果")

        if issues:
            return ReviewReport(
                decision=ReviewDecision.WARN,
                reviewer=self.name,
                reason="; ".join(issues),
                score=0.8,
                details=issues,
            )

        return ReviewReport(
            decision=ReviewDecision.APPROVE,
            reviewer=self.name,
            reason="输出检查通过",
            score=1.0,
        )


class ReviewPipeline:
    def __init__(self):
        self.reviewers: list[BaseReviewer] = [
            SafetyReviewer(),
            PermissionReviewer(),
            OutputReviewer(),
        ]
        self.reviewers.sort(key=lambda r: r.priority, reverse=True)

    def add_reviewer(self, reviewer: BaseReviewer):
        self.reviewers.append(reviewer)
        self.reviewers.sort(key=lambda r: r.priority, reverse=True)

    def review(
        self,
        task: Task,
        message: Message | None = None,
        stage: ReviewStage = ReviewStage.PRE_EXECUTION,
    ) -> tuple[Result, list[ReviewReport]]:
        reports: list[ReviewReport] = []
        final_result = Result()

        for reviewer in self.reviewers:
            report = reviewer.review(task, message, stage=stage)
            reports.append(report)

            if report.decision == ReviewDecision.REJECT and reviewer.is_blocking():
                final_result.blocked(report.reason, reviewer=reviewer.name)
                final_result.metadata["blocked_by"] = reviewer.name
                task.transition(TaskStatus.REJECTED)
                task.error = report.reason
                task.add_log(f"[{reviewer.name}] 审查拒绝: {report.reason}")
                return final_result, reports

            if report.decision == ReviewDecision.WARN:
                final_result.review_notes.append(f"[{reviewer.name}] {report.reason}")

        final_result.success("审查通过")
        task.add_log(f"[{stage.value}] 审查通过 ({len(reports)} 个审查器)")
        return final_result, reports
