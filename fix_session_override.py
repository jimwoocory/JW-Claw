
import json

sessions_path = '/Users/dianchi/.openclaw/agents/main/sessions/sessions.json'

with open(sessions_path, 'r', encoding='utf-8') as f:
    sessions = json.load(f)

fixed_count = 0
for session_id, session_data in sessions.items():
    if isinstance(session_data, dict):
        # 清除模型覆盖设置
        if 'providerOverride' in session_data:
            del session_data['providerOverride']
            fixed_count += 1
        if 'modelOverride' in session_data:
            del session_data['modelOverride']
            fixed_count += 1
        if 'fallbackNoticeSelectedModel' in session_data:
            del session_data['fallbackNoticeSelectedModel']
        if 'fallbackNoticeActiveModel' in session_data:
            del session_data['fallbackNoticeActiveModel']
        if 'fallbackNoticeReason' in session_data:
            del session_data['fallbackNoticeReason']

with open(sessions_path, 'w', encoding='utf-8') as f:
    json.dump(sessions, f, indent=2, ensure_ascii=False)

print(f"✅ 已清除 {fixed_count} 个会话的模型覆盖设置")
