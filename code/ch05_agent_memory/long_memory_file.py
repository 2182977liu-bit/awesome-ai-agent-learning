# long_memory_file.py
"""
基于文件存储的长期记忆
把用户的个人信息保存到 JSON 文件中
"""
import os
import json

MEMORY_FILE = "user_memory.json"


class LongTermMemory:
    """
    基于文件的长期记忆
    用 JSON 文件存储用户的个人信息和偏好
    """

    def __init__(self, filepath: str = MEMORY_FILE):
        self.filepath = filepath
        self.data = self._load()

    def _load(self) -> dict:
        """从文件加载记忆"""
        if os.path.exists(self.filepath):
            with open(self.filepath, "r", encoding="utf-8") as f:
                return json.load(f)
        return {"user_info": {}, "preferences": {}, "history": []}

    def _save(self):
        """保存记忆到文件"""
        with open(self.filepath, "w", encoding="utf-8") as f:
            json.dump(self.data, f, ensure_ascii=False, indent=2)

    def save_user_info(self, key: str, value: str):
        """保存用户信息"""
        self.data["user_info"][key] = value
        self._save()

    def get_user_info(self, key: str) -> str | None:
        """获取用户信息"""
        return self.data["user_info"].get(key)

    def get_all_user_info(self) -> str:
        """获取所有用户信息（用于拼接到 system prompt）"""
        if not self.data["user_info"]:
            return ""
        info_lines = [f"- {k}: {v}" for k, v in self.data["user_info"].items()]
        return "已知的用户信息：\n" + "\n".join(info_lines)

    def add_history(self, content: str):
        """添加历史记录"""
        self.data["history"].append(content)
        # 只保留最近 50 条
        self.data["history"] = self.data["history"][-50:]
        self._save()
