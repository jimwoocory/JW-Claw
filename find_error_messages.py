
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Searching for error messages in conversations ===")

try:
    cursor.execute("SELECT id, messages FROM conversations")
    convs = cursor.fetchall()
    print("Found %d conversations" % len(convs))
    
    found_count = 0
    
    for conv_id, messages_json in convs:
        if not messages_json:
            continue
            
        try:
            messages = json.loads(messages_json)
            
            for msg in messages:
                if isinstance(msg, dict):
                    content = msg.get('content', '')
                    if isinstance(content, str):
                        if 'KERNEL_PANIC' in content or 'Docker Daemon' in content or '错误定位' in content:
                            found_count += 1
                            print("\n⚠️  Found error in conversation ID: %s" % conv_id)
                            print("   Snippet: %s" % content[:200])
        except Exception as e:
            pass
    
    if found_count == 0:
        print("\n✅ No error messages found in conversations")
    else:
        print("\n⚠️  Found %d conversations with error messages" % found_count)
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\nDone.")

