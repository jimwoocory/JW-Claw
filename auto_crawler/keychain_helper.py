"""
macOS Keychain Helper
安全从 macOS Keychain 读取敏感信息
"""

import subprocess
import logging

logger = logging.getLogger(__name__)


def get_password(service: str, account: str) -> str:
    """
    从 macOS Keychain 获取密码

    Args:
        service: Keychain 服务名称
        account: 账户名称

    Returns:
        密码字符串，失败返回 None
    """
    try:
        result = subprocess.run(
            ["security", "find-generic-password", "-s", service, "-a", account, "-w"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 and result.stdout:
            return result.stdout.strip()
        return None
    except subprocess.TimeoutExpired:
        logger.error(f"Keychain 查询超时: {service}/{account}")
        return None
    except Exception as e:
        logger.error(f"Keychain 查询失败: {e}")
        return None


def set_password(service: str, account: str, password: str) -> bool:
    """
    存储密码到 macOS Keychain

    Args:
        service: Keychain 服务名称
        account: 账户名称
        password: 密码

    Returns:
        成功返回 True
    """
    try:
        subprocess.run(
            ["security", "add-generic-password", "-s", service, "-a", account, "-w", password],
            capture_output=True,
            check=True,
            timeout=10
        )
        logger.info(f"已存储密钥到 Keychain: {service}/{account}")
        return True
    except subprocess.CalledProcessError as e:
        logger.error(f"Keychain 存储失败: {e}")
        return False
    except Exception as e:
        logger.error(f"Keychain 存储异常: {e}")
        return False


def delete_password(service: str, account: str) -> bool:
    """删除 Keychain 中的密码"""
    try:
        subprocess.run(
            ["security", "delete-generic-password", "-s", service, "-a", account],
            capture_output=True,
            timeout=5
        )
        logger.info(f"已删除 Keychain 密钥: {service}/{account}")
        return True
    except Exception as e:
        logger.error(f"Keychain 删除失败: {e}")
        return False


def check_keychain_access() -> dict:
    """检查脚本是否有 Keychain 访问权限"""
    try:
        subprocess.run(
            ["security", "list-keychains"],
            capture_output=True,
            timeout=5
        )
        return {"accessible": True, "method": "keychain"}
    except Exception:
        return {"accessible": False, "method": "keychain"}


class SecureConfig:
    """安全的配置读取类"""

    SERVICE_NAME = "OpenClaw-AutoCrawler"

    @classmethod
    def get_ragflow_key(cls) -> str:
        """获取 RAGFlow API Key"""
        return get_password(cls.SERVICE_NAME, "RAGFLOW_API_KEY")

    @classmethod
    def set_ragflow_key(cls, key: str) -> bool:
        """存储 RAGFlow API Key"""
        return set_password(cls.SERVICE_NAME, "RAGFLOW_API_KEY", key)

    @classmethod
    def get_tavily_key(cls) -> str:
        """获取 Tavily API Key"""
        return get_password(cls.SERVICE_NAME, "TAVILY_API_KEY")

    @classmethod
    def set_tavily_key(cls, key: str) -> bool:
        """存储 Tavily API Key"""
        return set_password(cls.SERVICE_NAME, "TAVILY_API_KEY", key)

    @classmethod
    def get_kb_id(cls, category: str) -> str:
        """获取知识库 ID"""
        return get_password(cls.SERVICE_NAME, f"KB_ID_{category.upper()}")
