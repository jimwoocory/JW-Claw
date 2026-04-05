
import sqlite3
import json

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Checking personas table ===")
try:
    cursor.execute("SELECT * FROM personas")
    personas = cursor.fetchall()
    print("Found %d personas" % len(personas))
    
    for persona in personas:
        print("\n--- Persona ---")
        print("ID: %s" % str(persona[0] if len(persona) &gt; 0 else None))
        print("Name: %s" % str(persona[1] if len(persona) &gt; 1 else None))
        
        if len(persona) &gt; 2 and persona[2]:
            try:
                data = json.loads(persona[2])
                if 'prompt' in data:
                    prompt = data['prompt']
                    if 'KERNEL_PANIC' in prompt or 'Docker Daemon' in prompt:
                        print("⚠️  FOUND ERROR IN PROMPT!")
                        print("Prompt contains error message")
            except:
                pass
except Exception as e:
    print("Error: %s" % e)

conn.close()

