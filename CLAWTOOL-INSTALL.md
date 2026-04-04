# ClawTeam for OpenClaw 安装指南

## 前置需求

1. **Python 3.10+** - ClawTeam 需要 Python 3.10 或更高版本
2. **tmux** - 用于多窗口管理
3. **OpenClaw** - 已安装并配置好

## 安装步骤

### 1. 安装 Python 3.10+（如果需要）

```bash
brew install python@3.12
```

### 2. 安装 tmux（如果需要）

```bash
brew install tmux
```

### 3. 运行安装脚本

```bash
cd /Users/dianchi/Openclaw
chmod +x install-clawteam.sh
./install-clawteam.sh
```

### 4. 手动复制 Skill 文件（如果脚本无法访问 ~/.openclaw/）

```bash
mkdir -p ~/.openclaw/workspace/skills/clawteam
cp /Users/dianchi/Openclaw/skills/clawteam/SKILL.md ~/.openclaw/workspace/skills/clawteam/SKILL.md
```

### 5. 验证安装

```bash
clawteam --help
```

## 项目结构

```
/Users/dianchi/Openclaw/
├── ClawTeam-OpenClaw/          # ClawTeam 仓库
├── skills/clawteam/SKILL.md    # ClawTeam skill 文件
├── install-clawteam.sh          # 自动安装脚本
└── CLAWTOOL-INSTALL.md          # 本文档
```

## 使用 ClawTeam

### 快速开始 - 使用模板

```bash
# 启动一个预定义的团队模板
clawteam launch hedge-fund --team fund1
clawteam launch code-review --team review1
clawteam launch research-paper --team paper1
```

### 手动设置团队

```bash
# 1. 创建团队和领导
clawteam team spawn-team my-team -d "构建一个 Web 应用" -n leader

# 2. 创建任务（支持依赖关系）
clawteam task create my-team "设计 API 架构" -o architect
# 获取任务 ID，例如: abc123

clawteam task create my-team "实现认证" -o backend --blocked-by abc123
clawteam task create my-team "构建前端" -o frontend --blocked-by abc123
clawteam task create my-team "编写测试" -o tester

# 3. 生成代理（每个都有自己的 tmux 窗口 + git worktree）
clawteam spawn -t my-team -n architect --task "为 Web 应用设计 API 架构"
clawteam spawn -t my-team -n backend --task "实现 OAuth2 认证"
clawteam spawn -t my-team -n frontend --task "构建 React 仪表板"

# 4. 监控
clawteam board show my-team        # 看板视图
clawteam board attach my-team      # Tmux 平铺视图（所有代理并排显示）
clawteam board serve --port 8080   # Web 仪表板
```

## 更多信息

- 查看 [ClawTeam-OpenClaw/README.md](file:///Users/dianchi/Openclaw/ClawTeam-OpenClaw/README.md)
- 查看 [SKILL.md](file:///Users/dianchi/Openclaw/skills/clawteam/SKILL.md) 了解完整的命令参考
