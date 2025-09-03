from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm
from pydantic import BaseModel
from typing import Optional
import jwt
from datetime import datetime, timedelta
# 路由器
auth_router = APIRouter()

# 安全配置
SECRET_KEY = "your-secret-key-change-in-production"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 480

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

# 数据模型
class User(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    is_active: Optional[bool] = True
    created_at: Optional[str] = None
    role: Optional[str] = "user"


class Token(BaseModel):
    access_token: str
    token_type: str
    expires_in: int
    user: User

# 导入用户服务
from ..services.user_service import user_service

def get_user(username: str):
    """获取用户"""
    user_dict = user_service.get_user_by_username(username)
    if user_dict:
        return User(**user_dict)
    return None

def authenticate_user(username: str, password: str):
    """认证用户"""
    print(f"Authenticating user: {username}")
    
    user_dict = user_service.authenticate_user(username, password)
    if user_dict:
        print("Authentication successful")
        return User(**user_dict)
    else:
        print("Authentication failed")
        return False

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    """创建访问令牌"""
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=15)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        username: str = payload.get("sub")
        if username is None:
            raise credentials_exception
    except jwt.PyJWTError:
        raise credentials_exception
    user = get_user(username=username)
    if user is None:
        raise credentials_exception
    return user

@auth_router.post("/login")
async def login(form_data: OAuth2PasswordRequestForm = Depends()):
    """用户登录"""
    print(f"Login attempt: username={form_data.username}, password={form_data.password}")
    
    try:
        user = authenticate_user(form_data.username, form_data.password)
        if not user:
            print("Authentication failed")
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="用户名或密码错误",
                headers={"WWW-Authenticate": "Bearer"},
            )
        print("Authentication successful")
        access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": user.username}, expires_delta=access_token_expires
        )
        
        return {
            "access_token": access_token,
            "token_type": "bearer", 
            "expires_in": ACCESS_TOKEN_EXPIRE_MINUTES * 60,
            "user": {
                "id": user.id,
                "username": user.username,
                "email": user.email or ""
            }
        }
    except Exception as e:
        print(f"Login error: {e}")
        import traceback
        traceback.print_exc()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录过程出错: {str(e)}"
        )

@auth_router.post("/logout")
async def logout():
    """用户登出"""
    return {"message": "Successfully logged out"}

@auth_router.get("/me", response_model=User)
async def read_users_me(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user

@auth_router.get("/test")
async def test_auth():
    """测试认证端点"""
    users = user_service.get_all_users()
    return {
        "message": "Auth API is working",
        "users": [user['username'] for user in users],
        "user_count": len(users)
    }