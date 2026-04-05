
import sqlite3

db_path = '/Users/dianchi/Openclaw/data/data_v4.db'
conn = sqlite3.connect(db_path)
cursor = conn.cursor()

print("=== 清理并更新错误提示信息 ===")

# 更新 DevOps_Console 的错误信息
print("\n1. 更新 DevOps_Console 的 custom_error_message...")
new_devops_error = "⚠️ [系统提示] 无法完成指令。\n状态：请检查本地 OpenClaw Core 服务是否正常运行（端口 18789）。\n建议：使用 ./status_local.sh 检查服务状态，或使用 ./start_local.sh 重启服务。"

cursor.execute(
    "UPDATE personas SET custom_error_message = ? WHERE persona_id = 'DevOps_Console'",
    (new_devops_error,)
)
print("   ✅ 已更新")

# 更新 Enterprise_Ops_Kernel 的错误信息
print("\n2. 更新 Enterprise_Ops_Kernel 的 custom_error_message...")
new_ops_error = "⚠️ [系统提示] 核心链路暂时失去响应。\n可能原因：网络波动或 OpenClaw Core 服务未启动。\n建议：检查本地服务状态或重新启动服务。"

cursor.execute(
    "UPDATE personas SET custom_error_message = ? WHERE persona_id = 'Enterprise_Ops_Kernel'",
    (new_ops_error,)
)
print("   ✅ 已更新")

# 提交更改
conn.commit()
print("\n✅ 所有更改已保存到数据库")

# 验证更改
print("\n=== 验证更新结果 ===")
cursor.execute("SELECT persona_id, custom_error_message FROM personas WHERE persona_id IN ('DevOps_Console', 'Enterprise_Ops_Kernel')")
results = cursor.fetchall()

for persona_id, error_msg in results:
    print(f"\n{persona_id}:")
    print(f"  {error_msg[:200]}...")

conn.close()
print("\n完成！")
