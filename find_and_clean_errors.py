
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Searching for error messages in conversations ===")

try:
    cursor.execute("SELECT conversation_id, content FROM conversations")
    convs = cursor.fetchall()
    print("Found %d conversations" % len(convs))
    
    found_count = 0
    convs_to_clean = []
    
    for conv_id, content_json in convs:
        if not content_json:
            continue
            
        try:
            content = json.loads(content_json)
            
            if isinstance(content, dict) or isinstance(content, list):
                content_str = json.dumps(content, ensure_ascii=False)
                if 'KERNEL_PANIC' in content_str or 'Docker Daemon' in content_str or '错误定位' in content_str:
                    found_count += 1
                    convs_to_clean.append(conv_id)
                    print("\n⚠️  Found error in conversation ID: %s" % conv_id)
                    print("   Has error messages")
        except Exception as e:
            pass
    
    if found_count == 0:
        print("\n✅ No error messages found in conversations")
    else:
        print("\n⚠️  Found %d conversations with error messages" % found_count)
        print("\nConversations to clean: %s" % convs_to_clean)
        
        print("\nDo you want to clean these conversations? (y/n)")
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\nDone.")

