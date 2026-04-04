
import sqlite3
import json

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Checking conversations ===")
try:
    cursor.execute("SELECT * FROM conversations")
    conversations = cursor.fetchall()
    print(f"Found {len(conversations)} conversations")
    
    for conv in conversations:
        conv_id = conv[0]
        conv_data_raw = conv[1]
        print(f"\n=== Conversation ID: {conv_id} ===")
        print(f"Raw data length: {len(conv_data_raw) if conv_data_raw else 0}")
        
        if conv_data_raw:
            try:
                conv_data = json.loads(conv_data_raw)
                print(f"Parsed successfully! Type: {type(conv_data)}")
                
                if isinstance(conv_data, dict) and 'messages' in conv_data:
                    print(f"Number of messages: {len(conv_data['messages'])}")
                    
                    for idx, msg in enumerate(conv_data['messages']):
                        print(f"\n  Message {idx}:")
                        if isinstance(msg, dict):
                            if 'role' in msg:
                                print(f"    Role: {msg['role']}")
                            if 'content' in msg:
                                content = msg['content']
                                if isinstance(content, list):
                                    print(f"    WARNING: Content is a LIST (may contain images)")
                                    for item_idx, item in enumerate(content):
                                        print(f"      Item {item_idx}: {type(item)}")
                                        if isinstance(item, dict):
                                            print(f"        Type: {item.get('type')}")
                                            if item.get('type') == 'image_url' or item.get('type') == 'image':
                                                print(f"        FOUND IMAGE IN CONTEXT!")
                                else:
                                    content_str = str(content)
                                    if len(content_str) &gt; 200:
                                        content_str = content_str[:200] + "..."
                                    print(f"    Content: {content_str}")
            except Exception as e:
                print(f"Failed to parse JSON: {e}")
                print(f"First 500 chars: {conv_data_raw[:500]}")
                
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

conn.close()

