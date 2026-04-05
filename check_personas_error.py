
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Checking personas for custom error messages ===")

try:
    cursor.execute("SELECT persona_id, name, custom_error_message, system_prompt FROM personas")
    personas = cursor.fetchall()
    print("Found %d personas" % len(personas))
    
    for persona_id, name, custom_error, system_prompt in personas:
        print("\nPersona: %s (ID: %s)" % (name, persona_id))
        
        if custom_error:
            print("  ⚠️  Has custom_error_message:")
            print("    %s" % custom_error[:200])
            
        if system_prompt:
            if 'KERNEL_PANIC' in system_prompt or 'Docker Daemon' in system_prompt or '错误定位' in system_prompt:
                print("  ⚠️  Found error in system_prompt!")
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\nDone.")

