
import os

FEATURE_FLAGS = {
    "RAGFLOW": os.getenv("OPENCLAW_RAGFLOW", "true").lower() == "true",
    "ASTRBOT": os.getenv("OPENCLAW_ASTRBOT", "true").lower() == "true",
    "CLAWTEAM": os.getenv("OPENCLAW_CLAWTEAM", "true").lower() == "true",
    "STAR_OFFICE_UI": os.getenv("OPENCLAW_STAR_OFFICE_UI", "true").lower() == "true",
    "LOSSLESS_CONTEXT": os.getenv("OPENCLAW_LOSSLESS_CONTEXT", "true").lower() == "true",
}


def is_feature_enabled(flag_name):
    return FEATURE_FLAGS.get(flag_name, False)


def enable_feature(flag_name):
    if flag_name in FEATURE_FLAGS:
        FEATURE_FLAGS[flag_name] = True


def disable_feature(flag_name):
    if flag_name in FEATURE_FLAGS:
        FEATURE_FLAGS[flag_name] = False


def get_feature_status():
    return FEATURE_FLAGS.copy()

