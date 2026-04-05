
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Checking database tables ===")
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
for table in tables:
    print("  - %s" % table[0])

print("\n=== Checking personas table ===")
try:
    cursor.execute("SELECT * FROM personas")
    personas = cursor.fetchall()
    print("Found %d personas" % len(personas))
    
    for i, persona in enumerate(personas):
        print("\nPersona %d:" % (i+1))
        if len(persona) &gt; 1:
            print("  Name: %s" % str(persona[1]))
        
        if len(persona) &gt; 2 and persona[2]:
            try:
                data = json.loads(persona[2])
                if 'prompt' in data:
                    prompt = data['prompt']
                    if 'KERNEL_PANIC' in prompt or 'Docker Daemon' in prompt:
                        print("  ⚠️  FOUND ERROR IN PROMPT!")
                        print("  Prompt snippet: %s" % prompt[:500])
            except Exception as e:
                print("  Error parsing JSON: %s" % e)
except Exception as e:
    print("Error: %s" % e)

print("\n=== Checking conversations table ===")
try:
    cursor.execute("SELECT * FROM conversations LIMIT 5")
    convs = cursor.fetchall()
    print("Found %d conversations (showing first 5)" % len(convs))
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\nDone.")

