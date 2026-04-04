
import sys
from pathlib import Path

print("=" * 60)
print("诊断 openclaw_core 导入诊断")
print("=" * 60)

OPENCLAW_DIR = Path("/Users/dianchi/Openclaw")
print(f"\n1. OPENCLAW_DIR: {OPENCLAW_DIR}")
print(f"2. OPENCLAW_DIR 是否存在: {OPENCLAW_DIR.exists()}")

sys.path.insert(0, str(OPENCLAW_DIR))
print(f"\n3. Python 路径已添加: {sys.path[:3]}")

print("\n" + "=" * 60)
print("尝试导入 feature_flags...")
print("=" * 60)

try:
    from openclaw_core import feature_flags
    print("✅ feature_flags 导入成功!")
    print(f"   FEATURE_FLAGS: {feature_flags.FEATURE_FLAGS}")
except Exception as e:
    print(f"❌ feature_flags 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("尝试导入 permission_system...")
print("=" * 60)

try:
    from openclaw_core import permission_system
    print("✅ permission_system 导入成功!")
    print(f"   PermissionManager: {permission_system.PermissionManager}")
except Exception as e:
    print(f"❌ permission_system 导入失败: {e}")
    import traceback
    traceback.print_exc()

print("\n" + "=" * 60)
print("诊断完成!")
print("=" * 60)

