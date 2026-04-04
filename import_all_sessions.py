
import sqlite3
import subprocess
from pathlib import Path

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

# 执行导入
tui_path = Path("/Users/dianchi/Openclaw/lossless-claw-enhanced/tui/lcm-tui")
if to_import:
    print(f"\n开始导入 {len(to_import)} 个会话...")
    for session_id in to_import:
        print(f"\n导入会话: {session_id}")
        try:
            # 先预览
            result = subprocess.run(
                [str(tui_path), "backfill", "main", session_id],
                capture_output=True,
                text=True,
                cwd="/Users/dianchi/Openclaw/lossless-claw-enhanced/tui"
            )
            print(result.stdout)
            if result.stderr:
                print("错误:", result.stderr)
            
            # 实际执行导入
            print("执行导入 (--apply)...")
            result = subprocess.run(
                [str(tui_path), "backfill", "main", session_id, "--apply"],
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
