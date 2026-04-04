
import sqlite3
import json

conn_backup = sqlite3.connect('/Users/dianchi/Openclaw/data.backup.20260329_165710/data_v4.db')
cursor_backup = conn_backup.cursor()

cursor_backup.execute("SELECT inner_conversation_id, content FROM conversations")
conversations = cursor_backup.fetchall()

for conv in conversations:
    conv_id = conv[0]
    content_raw = conv[1]
    print("\n=== Conversation ID: %s ===" % conv_id)
    if content_raw:
        try:
            content = json.loads(content_raw)
            print("Content type: %s" % type(content))
            if isinstance(content, dict):
                print("Keys: %s" % list(content.keys()))
                if 'messages' in content:
                    print("Number of messages: %d" % len(content['messages']))
                    for idx, msg in enumerate(content['messages'][:3]):
                        print("\n  Message %d:" % idx)
                        if isinstance(msg, dict):
                            if 'role' in msg:
                                print("    Role: %s" % msg['role'])
                            if 'content' in msg:
                                msg_content = msg['content']
                                if isinstance(msg_content, list):
                                    print("    Content is a list, length: %d" % len(msg_content))
                                else:
                                    msg_str = str(msg_content)
                                    if len(msg_str) &gt; 200:
                                        msg_str = msg_str[:200] + "..."
                                    print("    Content: %s" % msg_str)
        except Exception as e:
            print("Error parsing: %s" % e)
            print("Raw content first 200 chars: %s" % repr(content_raw[:200]))

conn_backup.close()
