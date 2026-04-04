
import ast
import sys

files_to_check = [
    '/Users/dianchi/Openclaw/openclaw_core/__init__.py',
    '/Users/dianchi/Openclaw/openclaw_core/feature_flags.py',
    '/Users/dianchi/Openclaw/openclaw_core/permission_system.py',
    '/Users/dianchi/Openclaw/openclaw_core/tasks.py',
    '/Users/dianchi/Openclaw/openclaw_core/memory.py',
    '/Users/dianchi/Openclaw/openclaw_core/coordinator.py',
    '/Users/dianchi/Openclaw/openclaw_core/mcp.py',
    '/Users/dianchi/Openclaw/openclaw_core/commands.py',
    '/Users/dianchi/Openclaw/openclaw_core/plugins.py',
    '/Users/dianchi/Openclaw/openclaw_core/tool_factory.py',
    '/Users/dianchi/Openclaw/openclaw_core/startup_optimizer.py',
    '/Users/dianchi/Openclaw/openclaw_core/ui_enhanced.py',
    '/Users/dianchi/Openclaw/openclaw_core/bridge.py',
    '/Users/dianchi/Openclaw/openclaw_core/skills_enhanced.py',
    '/Users/dianchi/Openclaw/openclaw_core/voice_mode.py',
    '/Users/dianchi/Openclaw/openclaw_core/proactive_kairos.py',
]

print("Checking openclaw_core files for syntax errors...\n")

all_ok = True
for file_path in files_to_check:
    try:
        with open(file_path, 'r') as f:
            content = f.read()
            ast.parse(content)
            print(f"✅ {file_path.split('/')[-1]}: OK")
    except SyntaxError as e:
        print(f"❌ {file_path.split('/')[-1]}: Error at line {e.lineno}")
        print(f"   {e.text}")
        all_ok = False
    except FileNotFoundError:
        print(f"⚠️  {file_path.split('/')[-1]}: File not found")

print(f"\n{'All files OK!' if all_ok else 'Some files have errors!'}")

