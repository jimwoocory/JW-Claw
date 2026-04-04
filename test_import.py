
import sys
sys.path.insert(0, '.')

try:
    from openclaw_core import FEATURE_FLAGS, PermissionManager, TaskManager, MemoryManager, Coordinator
    print('✅ Import successful')
except Exception as e:
    print(f'❌ Import failed: {e}')
    import traceback
    traceback.print_exc()

