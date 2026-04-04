
import sqlite3
import subprocess
import os
from pathlib import Path

# 从 openclaw.json 中读取 API key
openclaw_config = Path.home() / ".openclaw" / "openclaw.json"
import json
with open(openclaw_config, "r", encoding="utf-8") as f:
    config = json.load(f)

# 获取 aihubmix 的 API key
aihubmix_profile = config["auth"]["profiles"].get("aihubmix:default", {})
# 从 openclaw.json 中，我们看到 aihubmix 没有直接的 apiKey，
# 但我们可以尝试设置环境变量

# 连接到 LCM 数据库
db_path = Path.home() / ".openclaw" / "lcm.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取已导入的会话
cursor.execute("SELECT session_id FROM conversations;")
imported_sessions = {row[0] for row in cursor.fetchall()}
conn.close()

print(f"已导入的会话: {len(imported_sessions)} 个")

# 获取所有会话文件
sessions_dir = Path.home() / ".openclaw" / "agents" / "main" / "sessions"
jsonl_files = list(sessions_dir.glob("*.jsonl"))

print(f"\n找到的会话文件: {len(jsonl_files)} 个")

# 过滤出未导入的会话
to_import = []
for f in jsonl_files:
    session_id = f.stem
    if session_id not in imported_sessions:
        to_import.append(session_id)

print(f"需要导入的会话: {len(to_import)} 个")
for session_id in to_import:
    print(f"  - {session_id}")

# 执行导入 - 使用 aihubmix provider 和 qwen3.5 模型
tui_path = Path("/Users/dianchi/Openclaw/lossless-claw-enhanced/tui/lcm-tui")
if to_import:
    print(f"\n开始导入 {len(to_import)} 个会话...")
    for session_id in to_import:
        print(f"\n导入会话: {session_id}")
        try:
            # 使用 aihubmix provider 和 qwen3.5 模型
            result = subprocess.run(
                [
                    str(tui_path), "backfill", "main", session_id,
                    "--apply",
                    "--provider", "aihubmix",
                    "--model", "qwen3.5-397b-a17b"
                ],
                capture_output=True,
                text=True,
                cwd="/Users/dianchi/Openclaw/lossless-claw-enhanced/tui"
            )
            print(result.stdout)
            if result.stderr:
                print("错误:", result.stderr)
                
        except Exception as e:
            print(f"导入失败: {e}")
else:
    print("\n所有会话都已导入！")
