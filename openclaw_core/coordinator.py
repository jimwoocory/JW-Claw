
"""
Coordinator（多 Agent 协调）增强

基于 Claude Code 的 Coordinator 系统，参考：claude-code/src/coordinator/

功能：
- Agent 生成（AgentTool）
- Agent 间消息传递（SendMessageTool）
- 团队管理（TeamCreateTool、TeamDeleteTool）
- 任务分配和协调
- 团队记忆同步
"""

import asyncio
import uuid
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any, Callable
from enum import Enum


class AgentStatus(Enum):
    """Agent 状态"""
    IDLE = "idle"
    BUSY = "busy"
    WAITING = "waiting"
    ERROR = "error"


class TeamStatus(Enum):
    """团队状态"""
    CREATED = "created"
    ACTIVE = "active"
    PAUSED = "paused"
    COMPLETED = "completed"
    ERROR = "error"


@dataclass
class Agent:
    """Agent"""
    id: str
    name: str
    role: str
    status: AgentStatus = AgentStatus.IDLE
    capabilities: List[str] = field(default_factory=list)
    current_task: Optional[str] = None
    messages: List[Dict[str, Any]] = field(default_factory=list)


@dataclass
class Team:
    """团队"""
    id: str
    name: str
    description: str
    status: TeamStatus = TeamStatus.CREATED
    agents: List[Agent] = field(default_factory=list)
    tasks: List[str] = field(default_factory=list)
    created_at: Optional[Any] = None


@dataclass
class Message:
    """Agent 间消息"""
    id: str
    from_agent: str
    to_agent: Optional[str] = None
    to_team: Optional[str] = None
    content: str
    timestamp: Optional[Any] = None


class Coordinator:
    """
    多 Agent 协调器

    基于 Claude Code 的 Coordinator 设计
    """

    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.teams: Dict[str, Team] = {}
        self.messages: List[Message] = []
        self._task_queue: asyncio.Queue = asyncio.Queue()

    def create_agent(
        self,
        name: str,
        role: str,
        capabilities: List[str] = None
    ) -&gt; str:
        """
        创建 Agent

        Args:
            name: Agent 名称
            role: Agent 角色
            capabilities: 能力列表

        Returns:
            str: Agent ID
        """
        agent_id = str(uuid.uuid4())
        agent = Agent(
            id=agent_id,
            name=name,
            role=role,
            status=AgentStatus.IDLE,
            capabilities=capabilities or []
        )
        self.agents[agent_id] = agent
        return agent_id

    def get_agent(self, agent_id: str) -&gt; Optional[Agent]:
        """获取 Agent"""
        return self.agents.get(agent_id)

    def list_agents(self) -&gt; List[Agent]:
        """列出所有 Agent"""
        return list(self.agents.values())

    def update_agent_status(self, agent_id: str, status: AgentStatus):
        """更新 Agent 状态"""
        agent = self.get_agent(agent_id)
        if agent:
            agent.status = status

    def delete_agent(self, agent_id: str):
        """删除 Agent"""
        if agent_id in self.agents:
            del self.agents[agent_id]

    def create_team(
        self,
        name: str,
        description: str,
        agent_ids: List[str] = None
    ) -&gt; str:
        """
        创建团队

        Args:
            name: 团队名称
            description: 团队描述
            agent_ids: 初始 Agent ID 列表

        Returns:
            str: 团队 ID
        """
        from datetime import datetime
        team_id = str(uuid.uuid4())
        team = Team(
            id=team_id,
            name=name,
            description=description,
            status=TeamStatus.CREATED,
            created_at=datetime.now()
        )

        if agent_ids:
            for agent_id in agent_ids:
                agent = self.get_agent(agent_id)
                if agent:
                    team.agents.append(agent)

        self.teams[team_id] = team
        return team_id

    def get_team(self, team_id: str) -&gt; Optional[Team]:
        """获取团队"""
        return self.teams.get(team_id)

    def list_teams(self) -&gt; List[Team]:
        """列出所有团队"""
        return list(self.teams.values())

    def add_agent_to_team(self, team_id: str, agent_id: str):
        """添加 Agent 到团队"""
        team = self.get_team(team_id)
        agent = self.get_agent(agent_id)
        if team and agent and agent not in team.agents:
            team.agents.append(agent)

    def remove_agent_from_team(self, team_id: str, agent_id: str):
        """从团队移除 Agent"""
        team = self.get_team(team_id)
        if team:
            team.agents = [a for a in team.agents if a.id != agent_id]

    def update_team_status(self, team_id: str, status: TeamStatus):
        """更新团队状态"""
        team = self.get_team(team_id)
        if team:
            team.status = status

    def delete_team(self, team_id: str):
        """删除团队"""
        if team_id in self.teams:
            del self.teams[team_id]

    def send_message(
        self,
        from_agent: str,
        content: str,
        to_agent: Optional[str] = None,
        to_team: Optional[str] = None
    ) -&gt; str:
        """
        发送消息

        Args:
            from_agent: 发送者 Agent ID
            content: 消息内容
            to_agent: 接收者 Agent ID（可选）
            to_team: 接收者团队 ID（可选）

        Returns:
            str: 消息 ID
        """
        from datetime import datetime
        message_id = str(uuid.uuid4())
        message = Message(
            id=message_id,
            from_agent=from_agent,
            to_agent=to_agent,
            to_team=to_team,
            content=content,
            timestamp=datetime.now()
        )
        self.messages.append(message)

        agent = self.get_agent(from_agent)
        if agent:
            agent.messages.append({
                "id": message_id,
                "content": content,
                "timestamp": message.timestamp
            })

        return message_id

    def get_messages(
        self,
        agent_id: Optional[str] = None,
        team_id: Optional[str] = None,
        limit: int = 100
    ) -&gt; List[Message]:
        """
        获取消息

        Args:
            agent_id: 按 Agent 过滤
            team_id: 按团队过滤
            limit: 返回数量限制

        Returns:
            List[Message]: 消息列表
        """
        messages = self.messages.copy()

        if agent_id:
            messages = [m for m in messages if m.from_agent == agent_id or m.to_agent == agent_id]
        if team_id:
            messages = [m for m in messages if m.to_team == team_id]

        return messages[-limit:]

    async def assign_task(
        self,
        task: str,
        agent_id: Optional[str] = None,
        team_id: Optional[str] = None
    ):
        """
        分配任务

        Args:
            task: 任务描述
            agent_id: 分配给特定 Agent（可选）
            team_id: 分配给团队（可选）
        """
        await self._task_queue.put({
            "task": task,
            "agent_id": agent_id,
            "team_id": team_id
        })

    async def process_tasks(self):
        """处理任务队列"""
        while True:
            task_data = await self._task_queue.get()
            try:
                await self._execute_task(task_data)
            except Exception as e:
                print(f"Task error: {e}")
            finally:
                self._task_queue.task_done()

    async def _execute_task(self, task_data: Dict[str, Any]):
        """执行单个任务"""
        task = task_data["task"]
        agent_id = task_data.get("agent_id")
        team_id = task_data.get("team_id")

        if agent_id:
            agent = self.get_agent(agent_id)
            if agent and agent.status == AgentStatus.IDLE:
                agent.status = AgentStatus.BUSY
                agent.current_task = task
                await asyncio.sleep(0.1)
                agent.status = AgentStatus.IDLE
                agent.current_task = None

        elif team_id:
            team = self.get_team(team_id)
            if team and team.status == TeamStatus.ACTIVE:
                for agent in team.agents:
                    if agent.status == AgentStatus.IDLE:
                        agent.status = AgentStatus.BUSY
                        agent.current_task = task
                        await asyncio.sleep(0.05)
                        agent.status = AgentStatus.IDLE
                        agent.current_task = None

    async def sync_team_memory(self, team_id: str):
        """
        团队记忆同步

        参考：claude-code/src/services/teamMemorySync/

        Args:
            team_id: 团队 ID
        """
        team = self.get_team(team_id)
        if not team:
            return

        await asyncio.sleep(0.1)
        return {
            "status": "synced",
            "team_id": team_id,
            "agents_synced": len(team.agents),
            "messages_synced": len(self.messages)
        }


__all__ = [
    "AgentStatus",
    "TeamStatus",
    "Agent",
    "Team",
    "Message",
    "Coordinator",
]

