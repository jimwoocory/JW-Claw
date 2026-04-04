
import json
import os

# 更新 models.json
models_path = os.path.expanduser('~/.openclaw/agents/main/agent/models.json')
with open(models_path, 'r', encoding='utf-8') as f:
    models_data = json.load(f)

# 删除 ark provider
if 'ark' in models_data['providers']:
    del models_data['providers']['ark']
    print("✅ 已从 models.json 中删除 ark")

with open(models_path, 'w', encoding='utf-8') as f:
    json.dump(models_data, f, indent=2, ensure_ascii=False)
    print("✅ models.json 已更新")

# 更新 auth-profiles.json
auth_path = os.path.expanduser('~/.openclaw/agents/main/agent/auth-profiles.json')
with open(auth_path, 'r', encoding='utf-8') as f:
    auth_data = json.load(f)

# 更新 profiles
if 'ark:default' in auth_data['profiles']:
    del auth_data['profiles']['ark:default']
    print("✅ 已从 profiles 中删除 ark:default")

# 添加 volcengine:default
auth_data['profiles']['volcengine:default'] = {
    "type": "api_key",
    "provider": "volcengine",
    "key": "ed4fbb58-6e46-4aa3-8f3f-cde3a4712f5d"
}
print("✅ 已添加 volcengine:default")

# 更新 order
if 'ark' in auth_data['order']:
    del auth_data['order']['ark']
auth_data['order']['volcengine'] = ['volcengine:default']
print("✅ 已更新 order")

# 更新 lastGood
if 'ark' in auth_data.get('lastGood', {}):
    del auth_data['lastGood']['ark']
auth_data['lastGood']['volcengine'] = 'volcengine:default'
print("✅ 已更新 lastGood")

# 更新 usageStats
if 'ark:default' in auth_data.get('usageStats', {}):
    auth_data['usageStats']['volcengine:default'] = auth_data['usageStats']['ark:default']
    del auth_data['usageStats']['ark:default']
    print("✅ 已更新 usageStats")

with open(auth_path, 'w', encoding='utf-8') as f:
    json.dump(auth_data, f, indent=2, ensure_ascii=False)
    print("✅ auth-profiles.json 已更新")

print("\n🎉 所有配置已统一为 volcengine-火山引擎!")
