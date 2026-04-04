
import json
import os

file_path = os.path.expanduser('~/.openclaw/agents/main/agent/models.json')
with open(file_path, 'r', encoding='utf-8') as f:
    data = json.load(f)

if 'ark' in data['providers']:
    data['providers']['ark']['apiKey'] = 'ed4fbb58-6e46-4aa3-8f3f-cde3a4712f5d'

with open(file_path, 'w', encoding='utf-8') as f:
    json.dump(data, f, indent=2, ensure_ascii=False)

print('Fixed!')

