import json
import os
from typing import List, Optional, Dict
from datetime import datetime
from pathlib import Path

class UserService:
    def __init__(self, data_file: str = "../data/users.json"):
        self.data_file = Path(data_file)
        self.ensure_data_file_exists()
    
    def ensure_data_file_exists(self):
        """确保数据文件存在"""
        self.data_file.parent.mkdir(exist_ok=True)
        if not self.data_file.exists():
            self.save_users([])
    
    def load_users(self) -> List[Dict]:
        """从JSON文件加载用户数据"""
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return []
    
    def save_users(self, users: List[Dict]):
        """保存用户数据到JSON文件"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(users, f, ensure_ascii=False, indent=2)
    
    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """根据用户名获取用户"""
        users = self.load_users()
        for user in users:
            if user['username'] == username:
                return user
        return None
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """根据ID获取用户"""
        users = self.load_users()
        for user in users:
            if user['id'] == user_id:
                return user
        return None
    
    def get_all_users(self) -> List[Dict]:
        """获取所有用户（不包含密码）"""
        users = self.load_users()
        return [{k: v for k, v in user.items() if k != 'password'} for user in users]
    
    def create_user(self, username: str, password: str, email: str = "", role: str = "user") -> Dict:
        """创建新用户"""
        users = self.load_users()
        
        # 检查用户名是否已存在
        if any(user['username'] == username for user in users):
            raise ValueError(f"用户名 '{username}' 已存在")
        
        # 生成新的用户ID
        new_id = max([user.get('id', 0) for user in users], default=0) + 1
        
        # 创建新用户
        new_user = {
            "id": new_id,
            "username": username,
            "email": email,
            "password": password,
            "is_active": True,
            "created_at": datetime.now().isoformat(),
            "role": role
        }
        
        users.append(new_user)
        self.save_users(users)
        
        # 返回用户信息（不含密码）
        return {k: v for k, v in new_user.items() if k != 'password'}
    
    def update_user(self, user_id: int, **kwargs) -> Optional[Dict]:
        """更新用户信息"""
        users = self.load_users()
        for i, user in enumerate(users):
            if user['id'] == user_id:
                # 更新允许的字段
                allowed_fields = ['username', 'email', 'password', 'is_active', 'role']
                for field, value in kwargs.items():
                    if field in allowed_fields:
                        user[field] = value
                
                users[i] = user
                self.save_users(users)
                return {k: v for k, v in user.items() if k != 'password'}
        return None
    
    def delete_user(self, user_id: int) -> bool:
        """删除用户"""
        users = self.load_users()
        original_length = len(users)
        users = [user for user in users if user['id'] != user_id]
        
        if len(users) < original_length:
            self.save_users(users)
            return True
        return False
    
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """验证用户凭据"""
        user = self.get_user_by_username(username)
        if user and user.get('is_active', True) and user.get('password') == password:
            return {k: v for k, v in user.items() if k != 'password'}
        return None

# 创建全局用户服务实例
user_service = UserService()