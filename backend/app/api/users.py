from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from typing import List, Optional
from ..services.user_service import user_service
from .auth import get_current_user, User

users_router = APIRouter()

# 请求/响应模型
class UserCreate(BaseModel):
    username: str
    password: str
    email: Optional[str] = ""
    role: Optional[str] = "user"

class UserUpdate(BaseModel):
    username: Optional[str] = None
    email: Optional[str] = None
    password: Optional[str] = None
    is_active: Optional[bool] = None
    role: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    is_active: bool
    created_at: str
    role: str

@users_router.get("/", response_model=List[UserResponse])
async def get_all_users(current_user: User = Depends(get_current_user)):
    """获取所有用户列表（管理员权限）"""
    # 简单权限检查：只允许admin角色查看所有用户
    user_data = user_service.get_user_by_username(current_user.username)
    if not user_data or user_data.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限访问用户列表"
        )
    
    users = user_service.get_all_users()
    return users

@users_router.post("/", response_model=UserResponse)
async def create_user(user_data: UserCreate, current_user: User = Depends(get_current_user)):
    """创建新用户（管理员权限）"""
    # 权限检查
    current_user_data = user_service.get_user_by_username(current_user.username)
    if not current_user_data or current_user_data.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限创建用户"
        )
    
    try:
        new_user = user_service.create_user(
            username=user_data.username,
            password=user_data.password,
            email=user_data.email,
            role=user_data.role
        )
        return new_user
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@users_router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int, 
    user_data: UserUpdate, 
    current_user: User = Depends(get_current_user)
):
    """更新用户信息"""
    current_user_data = user_service.get_user_by_username(current_user.username)
    
    # 权限检查：管理员可以修改任何用户，普通用户只能修改自己
    if current_user_data.get('role') != 'admin' and current_user_data.get('id') != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限修改此用户信息"
        )
    
    # 普通用户不能修改自己的role
    update_data = user_data.dict(exclude_unset=True)
    if current_user_data.get('role') != 'admin' and 'role' in update_data:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限修改用户角色"
        )
    
    updated_user = user_service.update_user(user_id, **update_data)
    if not updated_user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return updated_user

@users_router.delete("/{user_id}")
async def delete_user(user_id: int, current_user: User = Depends(get_current_user)):
    """删除用户（管理员权限）"""
    current_user_data = user_service.get_user_by_username(current_user.username)
    if not current_user_data or current_user_data.get('role') != 'admin':
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限删除用户"
        )
    
    # 不允许删除自己
    if current_user_data.get('id') == user_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不能删除自己的账户"
        )
    
    success = user_service.delete_user(user_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return {"message": "用户删除成功"}

@users_router.get("/{user_id}", response_model=UserResponse)
async def get_user(user_id: int, current_user: User = Depends(get_current_user)):
    """获取单个用户信息"""
    current_user_data = user_service.get_user_by_username(current_user.username)
    
    # 权限检查：管理员可以查看任何用户，普通用户只能查看自己
    if current_user_data.get('role') != 'admin' and current_user_data.get('id') != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="没有权限查看此用户信息"
        )
    
    user = user_service.get_user_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    return user