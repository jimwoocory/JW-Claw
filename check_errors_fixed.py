
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 检查 personas 表中的错误信息 ===")

try:
    cursor.execute("SELECT id, persona_id, system_prompt, custom_error_message FROM personas")
    personas = cursor.fetchall()
    print("找到 %d 个 persona" % len(personas))
    
    for id, persona_id, system_prompt, custom_error in personas:
        print("\nPersona ID: %s (内部 ID: %s)" % (persona_id, id))
        
        if custom_error:
            print("  ⚠️  有 custom_error_message:")
            print("    %s" % custom_error[:500])
            
        if system_prompt:
            if 'KERNEL_PANIC' in system_prompt or 'Docker Daemon' in system_prompt or '错误定位' in system_prompt:
                print("  ⚠️  在 system_prompt 中找到错误!")
                print("    %s" % system_prompt[:500])
        
except Exception as e:
    print("Error: %s" % e)

print("\n=== 检查 conversations 表中的错误信息 ===")

try:
    cursor.execute("SELECT inner_conversation_id, conversation_id, content FROM conversations")
    convs = cursor.fetchall()
    print("找到 %d 个对话" % len(convs))
    
    found_count = 0
    
    for inner_id, conv_id, content_json in convs:
        if not content_json:
            continue
            
        try:
            content = json.loads(content_json)
            
            if isinstance(content, list):
                for msg in content:
                    if isinstance(msg, dict):
                        msg_content = msg.get('content', '')
                        if isinstance(msg_content, str):
                            if 'KERNEL_PANIC' in msg_content or 'Docker Daemon' in msg_content or '错误定位' in msg_content:
                                found_count += 1
                                print("\n⚠️  在对话 ID: %s (内部 ID: %s) 中找到错误" % (conv_id, inner_id))
                                print("   内容片段: %s" % msg_content[:300])
            elif isinstance(content, dict):
                msg_content = content.get('content', '')
                if isinstance(msg_content, str):
                    if 'KERNEL_PANIC' in msg_content or 'Docker Daemon' in msg_content or '错误定位' in msg_content:
                        found_count += 1
                        print("\n⚠️  在对话 ID: %s (内部 ID: %s) 中找到错误" % (conv_id, inner_id))
                        print("   内容片段: %s" % msg_content[:300])
        except Exception as e:
            pass
    
    if found_count == 0:
        print("\n✅ 在 conversations 中没有找到错误信息")
    else:
        print("\n⚠️  找到 %d 个包含错误信息的对话" % found_count)
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\n完成.")
