# Google Drive 上传监控系统

## 功能特性

### 1. 实时监控
- **刷新频率**: 1 秒自动刷新
- **上传速度**: 实时显示当前上传速度
- **每日额度**: 显示 Google Drive 750GB 每日限额使用情况

### 2. 正在上传区域
- 大号卡片显示正在上传的文件
- 显示文件名、路径、大小、速度
- **实时进度条**: 显示每个文件的上传百分比
- 绿色边框 + 脉冲动画
- 按文件大小排序

### 3. 排队等待区域
- 显示等待上传的文件列表
- 按大小排序（最多显示 50 个）

### 4. 上传归档区域
- 显示今日已完成的文件（最多 100 条）
- 按时间倒序排列
- **分页显示**: 每页 10 条，智能页码导航
- 显示完成时间

### 5. 统计卡片
- 正在上传数量
- 等待上传数量
- 已完成数量
- 实时上传速度

## 技术细节

### 后端 (upload-monitor.py)
- Python 3 HTTP 服务器
- HTTP Basic Auth 认证
- 解析 rclone 日志获取状态
- 优化的日志读取（最近 2000 行）
- 只统计今日上传量（减少计算）
- 支持 GiB/MiB/KiB 等多种单位

### 前端 (upload-monitor.html)
- 纯 HTML + CSS + JavaScript
- 1 秒自动刷新
- 响应式设计
- 渐变色进度条
- 智能分页（省略号显示）

### 日志解析
- 支持 rclone 多行日志格式
- 正则匹配 `Transferring:` 行
- 提取文件路径、百分比、大小、速度
- 处理文件名省略号（…）

## 部署说明

### 1. 文件位置
```
/tmp/upload-monitor.py          # 后端服务
/tmp/upload-monitor.html        # 前端页面
/etc/systemd/system/upload-monitor.service  # systemd 服务
```

### 2. 启动服务
```bash
systemctl enable upload-monitor.service
systemctl start upload-monitor.service
systemctl status upload-monitor.service
```

### 3. 访问地址
```
http://54.37.81.236:8888
用户名: jdyyds
密码: f15015699065
```

### 4. 日志查看
```bash
journalctl -u upload-monitor.service -f
```

## 配置参数

### 认证信息 (upload-monitor.py)
```python
USERNAME = 'jdyyds'
PASSWORD = 'f15015699065'
```

### 端口 (upload-monitor.py)
```python
def run_server(port=8888):
```

### 刷新频率 (upload-monitor.html)
```javascript
setInterval(loadData, 1000);  // 1 秒刷新
```

### 分页大小 (upload-monitor.html)
```javascript
let pageSize = 10;  // 每页 10 条
```

### 日志文件路径 (upload-monitor.py)
```python
log_file = '/var/log/rclone-gdrive.log'
```

## 性能优化

1. **日志读取优化**
   - 只读取最近 2000 行（速度和队列信息）
   - 已完成文件只处理今日的
   - 最多返回 100 条已完成记录

2. **前端优化**
   - 1 秒刷新（快速响应）
   - 分页显示（减少 DOM 渲染）
   - 智能页码（省略号显示）

3. **API 响应时间**
   - 约 0.5 秒（优化后）

## 故障排查

### 问题：上传监控不显示正在上传的文件
**原因**: rclone 日志格式变化或正则匹配失败
**解决**: 检查日志格式，调整正则表达式

### 问题：页面加载慢
**原因**: 日志文件过大
**解决**: 增加日志轮转，限制日志大小

### 问题：进度条不显示
**原因**: rclone 日志中没有百分比信息
**解决**: 确保 rclone 使用 `-P` 或 `--progress` 参数

## 更新记录

### 2026-02-10
- ✅ 刷新频率从 3 秒改为 1 秒
- ✅ 添加单文件上传进度条
- ✅ 修复正在上传文件不显示的 bug
- ✅ 优化正则表达式支持 GiB 格式
- ✅ 分页改为每页 10 条
- ✅ 修复分页标志横向排列
- ✅ 优化日志读取性能

## 依赖项

- Python 3
- rclone (挂载 Google Drive)
- systemd

## 许可证

MIT License

## 版本历史

### v1.1 (2026-02-10 15:29)

#### Bug 修复
1. **统计数字一致性** ✅
   - 修复上方显示等待 0 条，下方显示 10 条的问题
   - 改用实际文件列表长度：`len(uploading_files)` 和 `len(pending_files)`
   - 不再依赖 rclone cache info（可能不准确）

2. **添加预估剩余时间** ✅
   - 显示位置：进度条旁边
   - 计算公式：`剩余字节 / 上传速度`
   - 格式化：
     - `< 1分钟`: "45秒"
     - `1-60分钟`: "55分50秒"
     - `> 1小时`: "1小时23分"
   - 图标：⏱️

3. **每日额度实时更新** ✅
   - 之前：只统计已完成文件
   - 现在：包含正在上传文件的已上传部分
   - 计算方式：`已完成总量 + Σ(正在上传文件大小 × 进度百分比)`
   - 每 1 秒随上传进度实时更新

#### 代码变更

**后端 (upload-monitor.py)**
```python
# 1. 修正统计数字
uploading = len(uploading_files)
pending = len(pending_files)

# 2. 添加剩余时间计算
def format_time(self, seconds):
    if seconds < 60:
        return f"{seconds}秒"
    elif seconds < 3600:
        minutes = seconds // 60
        secs = seconds % 60
        return f"{minutes}分{secs}秒" if secs > 0 else f"{minutes}分"
    else:
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        return f"{hours}小时{minutes}分" if minutes > 0 else f"{hours}小时"

# 3. 实时更新每日额度
for file in uploading_files.values():
    total_bytes = file.get('sizeBytes', 0)
    percent = int(file.get('percent', 0))
    uploaded_bytes = int(total_bytes * percent / 100)
    daily_uploaded += uploaded_bytes
```

**前端 (upload-monitor.html)**
```html
<!-- 显示剩余时间 -->
${file.eta ? `
<div class="stat-item">
    <span class="stat-label">剩余:</span>
    <span class="stat-value">⏱️ ${file.eta}</span>
</div>
` : ''}
```

#### 测试验证
- ✅ 统计数字一致：上方显示 2 条，下方显示 2 条
- ✅ 剩余时间准确：18.958 GB @ 3.129 MiB/s = 55分50秒
- ✅ 每日额度实时更新：146.18 GB → 158.7 GB（随 66% 进度增长）

### v1.0 (2026-02-10 15:00-15:20)
初始版本，详见上方功能特性。
