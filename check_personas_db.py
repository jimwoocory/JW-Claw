
import sqlite3
import json

conn = sqlite3.connect('/Users/dianchi/Openclaw/data/data_v4.db')
cursor = conn.cursor()

print("=== Checking personas table ===")
try:
    cursor.execute("SELECT * FROM personas")
    personas = cursor.fetchall()
    print(f"Found {len(personas)} personas")
    
    for persona in personas:
        print(f"\nRaw persona data: {persona}")
        persona_id = persona[0] if len(persona) &gt; 0 else None
        persona_name = persona[1] if len(persona) &gt; 1 else None
        persona_data_raw = persona[2] if len(persona) &gt; 2 else None
        
        print(f"Persona ID: {persona_id}")
        print(f"Name: {persona_name}")
        print(f"Data type: {type(persona_data_raw)}")
        
        if persona_data_raw and isinstance(persona_data_raw, str):
            try:
                persona_data = json.loads(persona_data_raw)
                print(f"Data keys: {list(persona_data.keys())}")
                if 'prompt' in persona_data:
                    prompt = persona_data['prompt']
                    print(f"Prompt length: {len(prompt)}")
                    if 'KERNEL_PANIC' in prompt or 'Docker Daemon' in prompt:
                        print("⚠️  FOUND ERROR MESSAGE IN PERSONA PROMPT!")
                        print("Prompt snippet:", prompt[:1000])
            except Exception as e:
                print(f"Failed to parse JSON: {e}")
                print(f"Raw data: {str(persona_data_raw)[:500]}")
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()

conn.close()

