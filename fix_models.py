
import json
import os

file_path = os.path.expanduser('~/.openclaw/agents/main/agent/models.json')
with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

providers = list(data['providers'].keys())
print(f"Current providers: {providers}")

if 'huggingface' in data['providers']:
    del data['providers']['huggingface']
    print("Removed huggingface provider")

with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print('Done!')

