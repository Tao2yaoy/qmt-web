---
name: web2net
status: backlog
created: 2025-09-03T13:42:27Z
progress: 0%
prd: .claude/prds/web2net.md
github: [Will be updated when synced to GitHub]
---

# Epic: Web2Net - 腾讯云部署

## Overview
将QMT-Web量化交易分析平台部署到腾讯云轻量服务器，通过自动化脚本实现一键部署，使用PM2进程管理和Nginx反向代理，支持50用户通过IP直接访问。

## Architecture Decisions

### 部署架构
**选择**: Nginx + PM2 + 直接进程部署  
**理由**: 轻量服务器环境，避免Docker复杂性，PM2提供进程管理和自动重启

### 网络架构  
```
Internet → 42.194.251.183:80 (Nginx) → Frontend:3000 (静态文件)
                                    → Backend:8000 (FastAPI)
```

### 目录结构
```
/opt/qmt-web/
├── app/              # 应用代码
├── data/             # 用户数据(users.json等)
├── logs/             # 应用日志
└── scripts/          # 部署和运维脚本
```

## Technical Approach

### Frontend Deployment
- **构建**: 使用`npm run build`生成生产版本
- **服务**: Nginx serve静态文件，配置API代理
- **优化**: 启用gzip压缩，设置缓存策略

### Backend Deployment  
- **运行**: PM2管理uvicorn进程
- **配置**: 生产环境变量，绑定0.0.0.0:8000
- **数据**: 确保users.json和日志目录存在

### Infrastructure Setup
- **系统**: 安装Node.js 18+, Python 3.9+, Nginx, PM2
- **防火墙**: 开放80, 8000, 3000端口
- **权限**: 创建qmt-web用户，配置sudo权限

## Implementation Strategy

### 开发方式
1. **本地准备**: 创建所有部署脚本和配置文件
2. **测试验证**: 本地测试脚本逻辑
3. **远程部署**: SSH到服务器执行部署
4. **验证测试**: 确认所有功能正常

### 风险缓解
- **备份策略**: 部署前备份现有配置
- **回滚机制**: 保留上一版本，支持快速回滚
- **分步部署**: 先部署后端，再部署前端，最后配置Nginx

## Task Breakdown Preview

基于PRD需求，实施将分解为以下6个核心任务:

- [ ] **环境依赖脚本**: 自动安装Node.js、Python、Nginx、PM2
- [ ] **应用构建配置**: 创建生产环境构建和配置文件  
- [ ] **PM2进程管理**: 配置前后端进程管理和自动重启
- [ ] **Nginx反向代理**: 配置统一入口和静态文件服务
- [ ] **一键部署脚本**: 整合所有步骤的主部署脚本
- [ ] **运维管理脚本**: 启动/停止/状态检查/日志查看脚本

## Dependencies

### 外部依赖
- **服务器访问**: SSH key或密码访问42.194.251.183
- **网络连接**: 服务器可访问npm和pip仓库
- **系统权限**: sudo权限用于安装系统包

### 内部依赖
- 当前应用代码稳定运行
- package.json和requirements.txt完整
- users.json用户管理系统正常工作

### 系统依赖
```bash
# 需要在服务器上安装
- Ubuntu 20.04+ (OS)
- Node.js 18+ (Frontend)  
- Python 3.9+ (Backend)
- Nginx 1.18+ (Reverse Proxy)
- PM2 latest (Process Manager)
```

## Success Criteria (Technical)

### 部署成功指标
- [ ] 自动部署脚本零错误完成
- [ ] http://42.194.251.183 返回正常页面
- [ ] 登录功能正常工作
- [ ] 所有API端点响应正常

### 性能指标
- [ ] 首页加载时间 < 5秒
- [ ] API平均响应时间 < 2秒
- [ ] 服务器重启后自动恢复服务
- [ ] 支持10人并发访问

### 稳定性指标  
- [ ] 连续运行24小时无故障
- [ ] 进程异常自动重启成功率 >= 90%
- [ ] 服务启动时间 < 30秒
- [ ] 内存使用率 < 80%

## Estimated Effort

### 总体时间估算
- **开发时间**: 1-2天（脚本开发和测试）
- **部署时间**: 0.5天（实际服务器部署）
- **验证时间**: 0.5天（功能测试和调优）

### 关键路径
1. 环境依赖安装 (2小时)
2. 应用构建配置 (3小时)  
3. Nginx和PM2配置 (3小时)
4. 集成部署脚本 (4小时)
5. 服务器部署测试 (4小时)

### 资源需求
- **开发人员**: 1人全职
- **服务器资源**: 腾讯云轻量服务器已提供
- **测试环境**: 利用目标服务器进行测试部署

### 技术风险评估
- **低风险**: 基于成熟技术栈，部署方案简单明确
- **主要风险点**: 服务器网络连接和包安装成功率
- **缓解措施**: 提供离线包和镜像源配置选项

## Tasks Created
- [ ] 001.md - 环境依赖安装脚本 (parallel: true)
- [ ] 002.md - 生产环境构建配置 (parallel: true) 
- [ ] 003.md - PM2进程管理配置 (parallel: true)
- [ ] 004.md - Nginx反向代理配置 (parallel: true)
- [ ] 005.md - 一键部署主脚本 (parallel: false, depends: 001-004)
- [ ] 006.md - 运维管理脚本集 (parallel: false, depends: 005)

Total tasks: 6
Parallel tasks: 4
Sequential tasks: 2
Estimated total effort: 20-26 hours

---

**下一步行动**: 开始任务分解和技术实现