
import sqlite3
import json
from pathlib import Path
from datetime import datetime

# 连接到 LCM 数据库
db_path = Path.home() / ".openclaw" / "lcm.db"
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# 获取已导入的会话
cursor.execute("SELECT session_id FROM conversations;")
imported_sessions = {row[0] for row in cursor.fetchall()}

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
        to_import.append(f)

print(f"需要导入的会话: {len(to_import)} 个")
for f in to_import:
    print(f"  - {f.name}")

# 简单导入 - 正确解析消息
for session_file in to_import:
    session_id = session_file.stem
    print(f"\n导入会话: {session_id}")
    
    try:
        # 1. 创建 conversation
        now = datetime.utcnow().isoformat()
        cursor.execute(
            "INSERT INTO conversations (session_id, session_key, created_at, updated_at) VALUES (?, ?, ?, ?)",
            (session_id, f"agent:main:{session_id}", now, now)
        )
        conv_id = cursor.lastrowid
        
        # 2. 读取并解析消息
        with open(session_file, "r", encoding="utf-8") as f:
            raw_entries = []
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    entry = json.loads(line)
                    raw_entries.append(entry)
                except Exception as e:
                    pass
        
        # 3. 只提取 type="message" 的条目
        messages = []
        for entry in raw_entries:
            if entry.get("type") == "message":
                msg = entry.get("message", {})
                messages.append(msg)
        
        print(f"  读取到 {len(messages)} 条消息")
        
        # 4. 插入消息和上下文项
        seq = 0
        for msg in messages:
            role = msg.get("role", "user")
            
            # 处理 role: toolResult -&gt; tool
            if role == "toolResult":
                role = "tool"
            
            # 提取 content
            content_parts = msg.get("content", [])
            if isinstance(content_parts, str):
                content = content_parts
            else:
                # 把 content 数组转成字符串
                content = json.dumps(content_parts, ensure_ascii=False)
            
            # 估算 token 数
            token_count = len(content) // 4
            
            # 插入消息
            cursor.execute(
                "INSERT INTO messages (conversation_id, seq, role, content, token_count, created_at) VALUES (?, ?, ?, ?, ?, ?)",
                (conv_id, seq, role, content, token_count, now)
            )
            msg_id = cursor.lastrowid
            
            # 插入到 context_items
            cursor.execute(
                "INSERT INTO context_items (conversation_id, ordinal, item_type, message_id, created_at) VALUES (?, ?, 'message', ?, ?)",
                (conv_id, seq, msg_id, now)
            )
            
            seq += 1
        
        # 5. 插入 bootstrap state
        cursor.execute(
            "INSERT INTO conversation_bootstrap_state (conversation_id, session_file_path, last_seen_size, last_seen_mtime_ms, last_processed_offset, updated_at) VALUES (?, ?, ?, 0, 0, ?)",
            (conv_id, str(session_file), session_file.stat().st_size, now)
        )
        
        conn.commit()
        print(f"  成功导入 {seq} 条消息到 conversation {conv_id}")
        
    except Exception as e:
        conn.rollback()
        print(f"  导入失败: {e}")
        import traceback
        traceback.print_exc()

conn.close()
print("\n导入完成！")
