
import sqlite3
import json

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 查看 DevOps_Console persona 完整信息 ===")

try:
    cursor.execute("SELECT * FROM personas WHERE persona_id = 'DevOps_Console'")
    persona = cursor.fetchone()
    
    if persona:
        print("\nPersona 完整字段：")
        cursor.execute("PRAGMA table_info(personas)")
        cols = cursor.fetchall()
        col_names = [col[1] for col in cols]
        
        for i, (name, value) in enumerate(zip(col_names, persona)):
            print(f"\n  {name}:")
            if value:
                if name in ['begin_dialogs', 'tools', 'skills']:
                    try:
                        parsed = json.loads(value)
                        print(f"    {json.dumps(parsed, indent=4, ensure_ascii=False)}")
                    except:
                        print(f"    {value}")
                else:
                    print(f"    {value}")
            else:
                print("    (空)")
        
except Exception as e:
    print("Error: %s" % e)

conn.close()
print("\n完成.")
