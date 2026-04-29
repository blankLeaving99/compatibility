"""结果存储管理：保存各测试的完成状态和分数到本地 JSON。"""
import json
import os
from pathlib import Path

def _get_app_dir() -> Path:
    """应用数据目录：放在应用同级，删掉应用文件夹即清空所有数据。

    - 打包成 exe 时：放在 exe 所在目录下的 data/
    - 直接运行脚本时：放在项目根目录下的 data/
    - 旧数据（~/.personality_suite/）会在首次运行时自动迁移过来
    """
    import sys as _sys
    if getattr(_sys, "frozen", False):
        base = Path(_sys.executable).resolve().parent
    else:
        # storage.py 在 app/ 下，向上一级是项目根
        base = Path(__file__).resolve().parent.parent
    return base / "data"


APP_DIR = _get_app_dir()
APP_DIR.mkdir(parents=True, exist_ok=True)
DATA_FILE = APP_DIR / "results.json"

# 迁移旧数据（如果存在）
_LEGACY_FILE = Path(os.path.expanduser("~")) / ".personality_suite" / "results.json"
if _LEGACY_FILE.exists() and not DATA_FILE.exists():
    try:
        import shutil as _shutil
        _shutil.copy2(_LEGACY_FILE, DATA_FILE)
    except Exception:
        pass


def load() -> dict:
    if not DATA_FILE.exists():
        return {}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def save(data: dict) -> None:
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def set_result(key: str, result: dict) -> None:
    data = load()
    data[key] = result
    save(data)


def get_result(key: str) -> dict | None:
    return load().get(key)


def clear_all() -> None:
    if DATA_FILE.exists():
        DATA_FILE.unlink()


def clear_results() -> None:
    """只清除测试结果，保留个人档案和好友。"""
    data = load()
    keep = {k: v for k, v in data.items() if k.startswith("_")}
    save(keep)


# ===== 个人档案 =====
def get_profile() -> dict:
    return load().get("_profile", {"name": ""})


def set_profile(profile: dict) -> None:
    data = load()
    data["_profile"] = profile
    save(data)


# ===== 好友管理 =====
def get_friends() -> dict:
    """返回好友字典 {昵称: {results: {...}, profile: {...}}}"""
    return load().get("_friends", {})


def add_friend(name: str, payload: dict) -> None:
    data = load()
    friends = data.get("_friends", {})
    friends[name] = payload
    data["_friends"] = friends
    save(data)


def remove_friend(name: str) -> None:
    data = load()
    friends = data.get("_friends", {})
    if name in friends:
        del friends[name]
        data["_friends"] = friends
        save(data)


def get_my_results() -> dict:
    """获取自己的测试结果（排除以 _ 开头的元数据键）。"""
    return {k: v for k, v in load().items() if not k.startswith("_")}


def export_payload() -> dict:
    """生成可导出给朋友的数据包。"""
    profile = get_profile()
    return {
        "app": "PersonalityTestSuite",
        "version": 1,
        "profile": profile,
        "results": get_my_results(),
    }


# ===== 设置 =====
DEFAULT_SETTINGS = {
    "theme": "light",        # light / dark / pink / minimal
    "sound": True,
    "font_scale": 1.0,
    "claude_api_key": "",
    "claude_model": "claude-3-5-sonnet-20241022",
    "language": "zh",
}


def get_settings() -> dict:
    s = load().get("_settings", {})
    return {**DEFAULT_SETTINGS, **s}


def update_setting(key: str, value) -> None:
    data = load()
    s = data.get("_settings", {})
    s[key] = value
    data["_settings"] = s
    save(data)


# ===== 历史记录 =====
import datetime


def add_history(test_key: str, snapshot: dict) -> None:
    data = load()
    hist = data.get("_history", [])
    hist.append({
        "ts": datetime.datetime.now().isoformat(timespec="seconds"),
        "test": test_key,
        "data": snapshot,
    })
    data["_history"] = hist[-200:]  # 保留最近 200 条
    save(data)


def get_history() -> list:
    return load().get("_history", [])


# ===== 成就 =====
def get_achievements() -> dict:
    return load().get("_achievements", {})


def unlock_achievement(aid: str, ts: str | None = None) -> bool:
    """解锁成就，返回 True 表示首次解锁。"""
    data = load()
    ach = data.get("_achievements", {})
    if aid in ach:
        return False
    ach[aid] = ts or datetime.datetime.now().isoformat(timespec="seconds")
    data["_achievements"] = ach
    save(data)
    return True


# ===== 好友备注 =====
def set_friend_note(name: str, note: str) -> None:
    data = load()
    friends = data.get("_friends", {})
    if name in friends:
        friends[name]["_note"] = note
        data["_friends"] = friends
        save(data)


def get_friend_note(name: str) -> str:
    f = get_friends().get(name, {})
    return f.get("_note", "")


# ===== 每日一题 =====
def get_daily_state() -> dict:
    return load().get("_daily", {"streak": 0, "last_date": "", "history": []})


def set_daily_state(state: dict) -> None:
    data = load()
    data["_daily"] = state
    save(data)


# ===== 完整备份 =====
def full_backup() -> dict:
    return load()


def full_restore(data: dict) -> None:
    save(data)
