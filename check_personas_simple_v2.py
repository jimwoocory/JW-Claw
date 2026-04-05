
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== Checking personas ===")

try:
    cursor.execute("SELECT * FROM personas")
    personas = cursor.fetchall()
    print("Found %d personas" % len(personas))
    
    for i, persona in enumerate(personas):
        print("\nPersona %d:" % (i+1))
        print("  Raw: %s" % str(persona)[:300])
        
        if len(persona) &gt; 3:
            custom_error = persona[7] if len(persona) &gt; 7 else None
            if custom_error:
                print("  ⚠️  custom_error_message: %s" % str(custom_error)[:200])
            
            system_prompt = persona[2] if len(persona) &gt; 2 else None
            if system_prompt:
                prompt_str = str(system_prompt)
                if 'KERNEL_PANIC' in prompt_str or 'Docker Daemon' in prompt_str or '错误定位' in prompt_str:
                    print("  ⚠️  Found error in system_prompt!")
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\nDone.")

