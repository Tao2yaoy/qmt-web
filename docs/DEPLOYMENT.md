# QMT-Web 部署指南

## 🎯 部署概述

QMT-Web 支持多种部署方式，包括传统部署、Docker容器化部署和生产环境优化部署。本文档提供详细的部署指南和最佳实践。

## 🚀 快速部署

### Windows 一键部署（推荐）

1. **系统要求**
   - Windows 10/11 64位
   - Python 3.9+ 
   - Node.js 16+
   - 8GB+ RAM
   - 20GB+ 可用磁盘空间

2. **运行部署脚本**
   ```cmd
   cd D:\qmt-web
   scripts\setup.bat
   scripts\start.bat
   ```

3. **验证部署**
   - 前端: http://localhost:3000
   - 后端: http://localhost:8000
   - API文档: http://localhost:8000/docs

## 🐳 Docker 部署

### 开发环境 Docker 部署

#### 1. 环境准备
```bash
# 安装 Docker Desktop (Windows)
# 下载地址: https://www.docker.com/products/docker-desktop/

# 验证安装
docker --version
docker-compose --version
```

#### 2. 配置环境变量
```bash
# 复制环境配置文件
copy .env.example .env

# 编辑 .env 文件，确保以下配置正确
QMT_PROJECT_PATH=D:\qmt-demo3
DATABASE_URL=sqlite:///./data/qmt_web.db
```

#### 3. 启动开发环境
```bash
# 构建并启动所有服务
docker-compose up --build

# 后台运行
docker-compose up -d

# 查看日志
docker-compose logs -f
```

#### 4. 常用 Docker 命令
```bash
# 停止所有服务
docker-compose down

# 重建特定服务
docker-compose build qmt-web-backend
docker-compose up -d qmt-web-backend

# 进入容器调试
docker-compose exec qmt-web-backend bash

# 查看服务状态
docker-compose ps

# 清理无用的镜像和容器
docker system prune
```

### 生产环境 Docker 部署

#### 1. 生产环境配置
```bash
# 创建生产环境配置文件
copy .env.example .env.production

# 编辑生产环境配置
# 注意：生产环境必须修改以下配置
SECRET_KEY=<strong-random-key-here>
DEBUG=false
CORS_ORIGINS=["https://your-domain.com"]
```

#### 2. 使用生产配置启动
```bash
# 使用生产环境配置
docker-compose -f docker-compose.yml --profile production up -d

# 或者使用单独的生产配置文件
docker-compose -f docker-compose.prod.yml up -d
```

#### 3. 生产环境优化配置
创建 `docker-compose.prod.yml`:
```yaml
version: '3.8'

services:
  qmt-web-backend:
    build:
      context: ./backend
      dockerfile: Dockerfile
      target: production
    container_name: qmt-web-api-prod
    restart: always
    environment:
      - DEBUG=false
      - LOG_LEVEL=INFO
    volumes:
      - D:/qmt-demo3:/app/qmt-project:ro
      - ./data:/app/data
      - ./logs:/app/logs
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/health"]
      interval: 30s
      timeout: 10s
      retries: 3
    deploy:
      resources:
        limits:
          memory: 1G
          cpus: '0.5'

  qmt-web-frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      target: production
    container_name: qmt-web-frontend-prod
    restart: always
    deploy:
      resources:
        limits:
          memory: 256M
          cpus: '0.25'

  nginx:
    image: nginx:alpine
    container_name: qmt-web-nginx-prod
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./nginx/conf.d:/etc/nginx/conf.d:ro
      - ./ssl:/etc/nginx/ssl:ro
    depends_on:
      - qmt-web-backend
      - qmt-web-frontend

  redis:
    image: redis:7-alpine
    container_name: qmt-web-redis-prod
    restart: always
    command: redis-server --appendonly yes --maxmemory 512mb --maxmemory-policy allkeys-lru
    volumes:
      - redis-data:/data

volumes:
  redis-data:
```

## 🏗️ 传统部署

### Linux 服务器部署

#### 1. 系统环境准备
```bash
# Ubuntu/Debian 系统
sudo apt update
sudo apt install -y python3.9 python3.9-venv python3-pip nodejs npm git curl

# CentOS/RHEL 系统
sudo yum update
sudo yum install -y python39 python39-pip nodejs npm git curl

# 创建应用用户
sudo useradd -m -s /bin/bash qmtweb
sudo mkdir -p /opt/qmt-web
sudo chown qmtweb:qmtweb /opt/qmt-web
```

#### 2. 部署应用代码
```bash
# 切换到应用用户
sudo su - qmtweb

# 克隆或复制代码到服务器
cd /opt/qmt-web
git clone <your-repo-url> .

# 或者从Windows机器复制
# scp -r D:\qmt-web\* user@server:/opt/qmt-web/
```

#### 3. 后端部署
```bash
cd /opt/qmt-web/backend

# 创建虚拟环境
python3.9 -m venv venv
source venv/bin/activate

# 安装依赖
pip install --upgrade pip
pip install -r requirements.txt

# 配置环境变量
cp ../.env.example .env
# 编辑 .env 文件

# 初始化数据库
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"

# 测试启动
uvicorn main:app --host 0.0.0.0 --port 8000
```

#### 4. 前端部署
```bash
cd /opt/qmt-web/frontend

# 安装依赖
npm install

# 构建生产版本
npm run build

# 配置Nginx服务前端静态文件
sudo cp -r build/* /var/www/qmt-web/
```

#### 5. 系统服务配置
```bash
# 创建后端系统服务
sudo tee /etc/systemd/system/qmt-web-backend.service > /dev/null <<EOF
[Unit]
Description=QMT-Web Backend Service
After=network.target

[Service]
Type=simple
User=qmtweb
Group=qmtweb
WorkingDirectory=/opt/qmt-web/backend
Environment=PATH=/opt/qmt-web/backend/venv/bin
EnvironmentFile=/opt/qmt-web/.env
ExecStart=/opt/qmt-web/backend/venv/bin/gunicorn main:app -w 4 -k uvicorn.workers.UvicornWorker -b 0.0.0.0:8000
Restart=always
RestartSec=3
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# 启动并启用服务
sudo systemctl daemon-reload
sudo systemctl enable qmt-web-backend
sudo systemctl start qmt-web-backend

# 检查服务状态
sudo systemctl status qmt-web-backend
```

#### 6. Nginx 反向代理配置
```bash
# 创建 Nginx 配置文件
sudo tee /etc/nginx/sites-available/qmt-web > /dev/null <<EOF
server {
    listen 80;
    server_name your-domain.com;

    # 前端静态文件
    location / {
        root /var/www/qmt-web;
        index index.html;
        try_files \$uri \$uri/ /index.html;
        
        # 静态资源缓存
        location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
            expires 1y;
            add_header Cache-Control "public, immutable";
        }
    }

    # 后端API代理
    location /api/ {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host \$host;
        proxy_set_header X-Real-IP \$remote_addr;
        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto \$scheme;
        
        # 超时设置
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # WebSocket 支持（如果需要）
    location /ws {
        proxy_pass http://127.0.0.1:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade \$http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host \$host;
        proxy_cache_bypass \$http_upgrade;
    }

    # 安全头设置
    add_header X-Content-Type-Options nosniff;
    add_header X-Frame-Options DENY;
    add_header X-XSS-Protection "1; mode=block";
    
    # 日志配置
    access_log /var/log/nginx/qmt-web.access.log;
    error_log /var/log/nginx/qmt-web.error.log;
}
EOF

# 启用站点
sudo ln -s /etc/nginx/sites-available/qmt-web /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl reload nginx
```

### Windows IIS 部署

#### 1. 安装 IIS 和相关模块
```powershell
# 启用IIS功能
Enable-WindowsOptionalFeature -Online -FeatureName IIS-WebServerRole
Enable-WindowsOptionalFeature -Online -FeatureName IIS-WebServer
Enable-WindowsOptionalFeature -Online -FeatureName IIS-CommonHttpFeatures
Enable-WindowsOptionalFeature -Online -FeatureName IIS-HttpRedirect
Enable-WindowsOptionalFeature -Online -FeatureName IIS-WebServerManagementTools

# 安装 URL Rewrite 模块
# 下载并安装: https://www.iis.net/downloads/microsoft/url-rewrite
```

#### 2. 配置应用程序池
```xml
<!-- web.config -->
<?xml version="1.0" encoding="utf-8"?>
<configuration>
  <system.webServer>
    <rewrite>
      <rules>
        <rule name="Backend API" stopProcessing="true">
          <match url="^api/(.*)" />
          <action type="Rewrite" url="http://localhost:8000/api/{R:1}" />
        </rule>
        <rule name="Frontend Routes" stopProcessing="true">
          <match url=".*" />
          <conditions logicalGrouping="MatchAll">
            <add input="{REQUEST_FILENAME}" matchType="IsFile" negate="true" />
            <add input="{REQUEST_FILENAME}" matchType="IsDirectory" negate="true" />
          </conditions>
          <action type="Rewrite" url="/" />
        </rule>
      </rules>
    </rewrite>
    <defaultDocument>
      <files>
        <clear />
        <add value="index.html" />
      </files>
    </defaultDocument>
  </system.webServer>
</configuration>
```

## 🔒 SSL/HTTPS 配置

### Let's Encrypt 免费证书（Linux）
```bash
# 安装 Certbot
sudo apt install certbot python3-certbot-nginx

# 获取证书
sudo certbot --nginx -d your-domain.com

# 自动续期
sudo crontab -e
# 添加以下行：
# 0 12 * * * /usr/bin/certbot renew --quiet
```

### 自签名证书（开发环境）
```bash
# 生成自签名证书
sudo mkdir -p /etc/nginx/ssl
sudo openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
    -keyout /etc/nginx/ssl/qmt-web.key \
    -out /etc/nginx/ssl/qmt-web.crt

# 更新 Nginx 配置
server {
    listen 443 ssl http2;
    server_name your-domain.com;

    ssl_certificate /etc/nginx/ssl/qmt-web.crt;
    ssl_certificate_key /etc/nginx/ssl/qmt-web.key;
    
    # SSL 优化配置
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_prefer_server_ciphers on;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512:ECDHE-RSA-AES256-GCM-SHA384:DHE-RSA-AES256-GCM-SHA384;
    ssl_session_timeout 10m;
    ssl_session_cache shared:SSL:10m;
    
    # 其他配置...
}

# HTTP 重定向到 HTTPS
server {
    listen 80;
    server_name your-domain.com;
    return 301 https://$server_name$request_uri;
}
```

## 📊 监控和日志

### 应用监控配置
```bash
# 创建日志目录
sudo mkdir -p /var/log/qmt-web
sudo chown qmtweb:qmtweb /var/log/qmt-web

# 配置日志轮转
sudo tee /etc/logrotate.d/qmt-web > /dev/null <<EOF
/var/log/qmt-web/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 0644 qmtweb qmtweb
    postrotate
        systemctl reload qmt-web-backend
    endscript
}
EOF
```

### Prometheus 监控集成
```yaml
# docker-compose.monitoring.yml
version: '3.8'

services:
  prometheus:
    image: prom/prometheus:latest
    container_name: qmt-web-prometheus
    ports:
      - "9090:9090"
    volumes:
      - ./monitoring/prometheus.yml:/etc/prometheus/prometheus.yml
      - prometheus-data:/prometheus
    command:
      - '--config.file=/etc/prometheus/prometheus.yml'
      - '--storage.tsdb.path=/prometheus'
      - '--web.console.libraries=/etc/prometheus/console_libraries'
      - '--web.console.templates=/etc/prometheus/consoles'

  grafana:
    image: grafana/grafana:latest
    container_name: qmt-web-grafana
    ports:
      - "3001:3000"
    volumes:
      - grafana-data:/var/lib/grafana
    environment:
      - GF_SECURITY_ADMIN_PASSWORD=admin123

volumes:
  prometheus-data:
  grafana-data:
```

### 健康检查配置
```python
# backend/app/api/health.py
from fastapi import APIRouter, Depends
from app.services.qmt_data_service import QMTDataService

router = APIRouter()

@router.get("/health")
async def health_check():
    """系统健康检查"""
    checks = {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "checks": {}
    }
    
    # 数据库检查
    try:
        # 检查数据库连接
        checks["checks"]["database"] = "healthy"
    except Exception as e:
        checks["checks"]["database"] = f"unhealthy: {str(e)}"
        checks["status"] = "unhealthy"
    
    # QMT连接检查
    try:
        qmt_service = QMTDataService()
        qmt_status = qmt_service.check_connection()
        checks["checks"]["qmt_connection"] = "healthy" if qmt_status else "unhealthy"
    except Exception as e:
        checks["checks"]["qmt_connection"] = f"unhealthy: {str(e)}"
        checks["status"] = "unhealthy"
    
    return checks
```

## 🚀 性能优化

### 数据库优化
```sql
-- SQLite 优化配置
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA cache_size = 1000000;
PRAGMA temp_store = memory;
PRAGMA mmap_size = 268435456;
```

### 缓存配置
```python
# backend/app/core/cache.py
from functools import lru_cache
import redis
from typing import Optional

class CacheManager:
    def __init__(self):
        self.redis_client: Optional[redis.Redis] = None
        self._init_redis()
    
    def _init_redis(self):
        try:
            self.redis_client = redis.Redis(
                host='localhost',
                port=6379,
                decode_responses=True,
                socket_connect_timeout=5,
                socket_timeout=5,
                retry_on_timeout=True
            )
            self.redis_client.ping()
        except:
            self.redis_client = None
    
    @lru_cache(maxsize=1000)
    def get_stock_price(self, stock_code: str) -> float:
        # 优先使用Redis缓存，降级到内存缓存
        if self.redis_client:
            cached_price = self.redis_client.get(f"price:{stock_code}")
            if cached_price:
                return float(cached_price)
        
        # 从QMT获取实时价格
        price = self._fetch_from_qmt(stock_code)
        
        # 缓存结果
        if self.redis_client and price:
            self.redis_client.setex(f"price:{stock_code}", 30, price)
        
        return price
```

### 前端构建优化
```json
// package.json
{
  "scripts": {
    "build": "GENERATE_SOURCEMAP=false craco build",
    "build:analyze": "npm run build && npx webpack-bundle-analyzer build/static/js/*.js"
  }
}
```

```javascript
// craco.config.js
const path = require('path');

module.exports = {
  webpack: {
    configure: (webpackConfig, { env, paths }) => {
      // 生产环境优化
      if (env === 'production') {
        // 代码分割优化
        webpackConfig.optimization.splitChunks = {
          chunks: 'all',
          cacheGroups: {
            vendor: {
              test: /[\\/]node_modules[\\/]/,
              name: 'vendors',
              chunks: 'all',
              priority: 10
            },
            echarts: {
              test: /[\\/]node_modules[\\/]echarts[\\/]/,
              name: 'echarts',
              chunks: 'all',
              priority: 20
            }
          }
        };
        
        // 压缩优化
        webpackConfig.optimization.minimize = true;
      }
      
      return webpackConfig;
    }
  }
};
```

## 🔧 故障排除

### 常见问题和解决方案

#### 1. QMT连接失败
```bash
# 检查QMT路径是否正确
ls -la /path/to/qmt-demo3

# 检查Python路径配置
python -c "import sys; print(sys.path)"

# 检查QMT进程是否运行
ps aux | grep qmt
```

#### 2. 数据库连接问题
```bash
# 检查数据库文件权限
ls -la data/qmt_web.db

# 重新初始化数据库
cd backend
source venv/bin/activate
python -c "from app.core.database import init_database; import asyncio; asyncio.run(init_database())"
```

#### 3. 端口占用问题
```bash
# 检查端口占用
netstat -tulpn | grep :8000
netstat -tulpn | grep :3000

# 杀死占用进程
sudo kill -9 <PID>

# 修改端口配置
export API_PORT=8001
export PORT=3001
```

#### 4. Docker 部署问题
```bash
# 检查Docker状态
docker --version
docker-compose --version

# 清理Docker缓存
docker system prune -a

# 查看容器日志
docker-compose logs -f qmt-web-backend
docker-compose logs -f qmt-web-frontend

# 重建容器
docker-compose down
docker-compose up --build
```

#### 5. 性能问题调试
```python
# backend/app/middleware/performance.py
import time
from fastapi import Request, Response

@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    
    # 记录慢请求
    if process_time > 1.0:
        logger.warning(f"Slow request: {request.url} took {process_time:.2f}s")
    
    return response
```

### 日志分析工具
```bash
# 分析访问日志
sudo tail -f /var/log/nginx/qmt-web.access.log | grep -E "(4[0-9]{2}|5[0-9]{2})"

# 分析应用日志
sudo journalctl -u qmt-web-backend -f

# 系统资源监控
htop
iostat -x 1
```

## 📈 扩展性规划

### 水平扩展方案
```yaml
# docker-compose.scale.yml
version: '3.8'

services:
  qmt-web-backend:
    # ... 配置
    deploy:
      replicas: 3

  nginx:
    # ... 配置
    volumes:
      - ./nginx/nginx-lb.conf:/etc/nginx/nginx.conf:ro

  redis:
    # ... 配置
    command: redis-server --appendonly yes --maxmemory 2gb
```

### 负载均衡配置
```nginx
# nginx/nginx-lb.conf
upstream backend {
    least_conn;
    server qmt-web-backend-1:8000 max_fails=3 fail_timeout=30s;
    server qmt-web-backend-2:8000 max_fails=3 fail_timeout=30s;
    server qmt-web-backend-3:8000 max_fails=3 fail_timeout=30s;
}

server {
    listen 80;
    
    location /api/ {
        proxy_pass http://backend;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        
        # 健康检查
        proxy_next_upstream error timeout invalid_header http_500 http_502 http_503 http_504;
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }
}
```

## 📋 部署检查清单

### 部署前检查
- [ ] 系统环境满足要求
- [ ] QMT项目路径正确配置
- [ ] 环境变量正确设置
- [ ] 数据库初始化完成
- [ ] 安全配置已更新
- [ ] 备份策略已制定

### 部署后验证
- [ ] 应用正常启动
- [ ] 健康检查通过
- [ ] API接口可正常访问
- [ ] QMT连接状态正常
- [ ] 用户登录功能正常
- [ ] 数据同步功能正常
- [ ] 日志记录正常
- [ ] 监控告警配置完成

### 性能验证
- [ ] 页面加载时间 < 3秒
- [ ] API响应时间 < 1秒
- [ ] 数据同步延迟 < 10秒
- [ ] 内存使用 < 2GB
- [ ] CPU使用率 < 80%

---

*此部署指南提供了QMT-Web项目的完整部署方案，涵盖开发、测试和生产环境的各种部署方式。请根据实际需求选择合适的部署方案。*

*最后更新: 2024年8月31日*