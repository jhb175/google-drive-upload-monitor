# Google Drive Upload Monitor

Real-time monitoring system for Google Drive uploads via rclone, with progress tracking, ETA calculation, and daily quota management.

![Version](https://img.shields.io/badge/version-1.1-blue)
![Python](https://img.shields.io/badge/python-3.x-green)
![License](https://img.shields.io/badge/license-MIT-orange)

## 🇨🇳 中文说明

Google Drive 上传监控系统 - 基于 rclone 的实时上传监控工具，提供进度跟踪、剩余时间预估和每日配额管理。

### 核心功能
- **实时监控**：1 秒刷新，即时显示上传状态
- **进度跟踪**：每个文件显示上传百分比和预估剩余时间
- **配额管理**：实时显示 Google Drive 每日 750GB 配额使用情况
- **队列管理**：显示正在上传、等待上传和已完成的文件
- **美观界面**：响应式设计，卡片式布局，分页显示

### 适用场景
- 服务器批量上传文件到 Google Drive
- PT 下载后自动上传到云盘
- 需要监控上传进度和速度
- 管理 Google Drive 每日配额

### 技术特点
- Python 3 后端 + 纯前端（无需数据库）
- 解析 rclone 日志获取实时状态
- HTTP Basic Auth 认证保护
- systemd 服务管理，开机自启
- API 响应时间 ~0.5 秒

### 快速开始
```bash
# 1. 克隆仓库
git clone https://github.com/jhb175/google-drive-upload-monitor.git

# 2. 修改认证信息（upload-monitor.py）
USERNAME = 'your_username'
PASSWORD = 'your_password'

# 3. 部署服务
sudo cp upload-monitor.py /tmp/
sudo cp upload-monitor.html /tmp/
sudo cp upload-monitor.service /etc/systemd/system/
sudo systemctl enable --now upload-monitor.service

# 4. 访问监控页面
http://your-server:8888
```

### 界面预览
```
📤 Google Drive 上传监控
最后更新：2026-02-10 15:30:45

☁️ Google Drive 每日额度 (750GB)
已使用: 158.7 GB  剩余: 591.3 GB  使用率: 21.2%
[████████████░░░░░░░░░░░░░░░░░░░░░░] 21.2%

🔄 正在上传 (1)  ⏳ 等待上传 (2)  ✅ 已完成 (230)  ⚡ 上传速度 (40.096 MiB/s)

🔄 正在上传
┌─────────────────────────────────────────┐
│ 🔄 疯狂动物城2 (2025) - 2160p.mkv      │
│ 电影/动画电影/疯狂动物城2 (2025)/...   │
│ 大小: 18.958 GB  速度: ⚡ 40.096 MiB/s │
│ 剩余: ⏱️ 8分31秒                        │
│ [████████████████████████░░░░░░░░░░] 66%│
└─────────────────────────────────────────┘
```

---

## ✨ Features

### 🚀 Real-time Monitoring
- **1-second refresh rate** for instant updates
- Live upload speed tracking
- Daily quota visualization (750GB limit)
- Progress bars with percentage display

### 📊 Upload Tracking
- **Individual file progress** with real-time percentage
- **ETA calculation** based on current speed
- File size and path display
- Upload queue management

### 📈 Statistics Dashboard
- Files currently uploading
- Files waiting in queue
- Completed files today
- Real-time upload speed
- Daily quota usage with gradient progress bar

### 🎨 User Interface
- Clean, responsive design
- Card-based layout for uploading files
- Paginated archive view (10 items per page)
- Smart pagination with ellipsis
- HTTP Basic Auth protection

## 📸 Screenshots

### Main Dashboard
- Real-time upload progress with ETA
- Daily quota tracking
- Statistics cards

### Upload Progress
```
🔄 Movie.mkv
/path/to/Movie.mkv
Size: 18.958 GB  Speed: ⚡ 40.096 MiB/s  Remaining: ⏱️ 8分31秒
[████████████████████████░░░░░░░░░░] 66%
```

## 🛠️ Installation

### Prerequisites
- Python 3.x
- rclone with Google Drive configured
- systemd (for service management)

### Quick Start

1. **Clone the repository**
```bash
git clone https://github.com/jhb175/google-drive-upload-monitor.git
cd google-drive-upload-monitor
```

2. **Configure authentication**
Edit `upload-monitor.py`:
```python
USERNAME = 'your_username'
PASSWORD = 'your_password'
```

3. **Update rclone log path** (if different)
```python
log_file = '/var/log/rclone-gdrive.log'
```

4. **Copy files**
```bash
sudo cp upload-monitor.py /tmp/
sudo cp upload-monitor.html /tmp/
sudo cp upload-monitor.service /etc/systemd/system/
```

5. **Start the service**
```bash
sudo systemctl daemon-reload
sudo systemctl enable upload-monitor.service
sudo systemctl start upload-monitor.service
```

6. **Access the dashboard**
```
http://your-server:8888
```

## ⚙️ Configuration

### Backend (upload-monitor.py)

```python
# Authentication
USERNAME = 'jdyyds'
PASSWORD = 'f15015699065'

# Server port
def run_server(port=8888):

# Rclone log file
log_file = '/var/log/rclone-gdrive.log'

# Log lines to read (performance tuning)
tail -2000  # Recent logs for speed/queue
```

### Frontend (upload-monitor.html)

```javascript
// Refresh interval (milliseconds)
setInterval(loadData, 1000);  // 1 second

// Items per page
let pageSize = 10;
```

## 📋 API Endpoints

### GET /api/upload-status

Returns JSON with current upload status:

```json
{
  "uploading": 1,
  "pending": 2,
  "completedTotal": 230,
  "uploadSpeed": "40.096 MiB/s",
  "dailyQuota": {
    "total": 750,
    "used": 158.7,
    "remaining": 591.3,
    "percent": 21.2
  },
  "uploadingFiles": [
    {
      "name": "Movie.mkv",
      "path": "/path/to/Movie.mkv",
      "size": "18.958Gi",
      "speed": "40.096Mi/s",
      "percent": "66",
      "eta": "8分31秒"
    }
  ],
  "pendingFiles": [...],
  "completedFiles": [...]
}
```

## 🔧 Troubleshooting

### Upload files not showing
**Cause**: Rclone log format mismatch  
**Solution**: Check log format and adjust regex in `upload-monitor.py`

### Slow page loading
**Cause**: Large log file  
**Solution**: Implement log rotation

### Progress bar not displaying
**Cause**: Rclone not showing progress  
**Solution**: Ensure rclone uses `-P` or `--progress` flag

## 📊 Performance

- **API Response Time**: ~0.5 seconds
- **Memory Usage**: ~10-15 MB
- **CPU Usage**: Minimal (<1%)
- **Log Processing**: 2000 lines per request

## 🔄 Version History

### v1.1 (2026-02-10)
- ✅ Fixed statistics consistency
- ✅ Added estimated time remaining (ETA)
- ✅ Real-time daily quota updates
- ✅ Improved pagination display

### v1.0 (2026-02-10)
- Initial release
- Real-time monitoring
- Progress tracking
- Daily quota management

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📄 License

MIT License - see LICENSE file for details

## 🙏 Acknowledgments

- Built for rclone Google Drive monitoring
- Inspired by the need for real-time upload tracking
- Designed for 24/7 server operations

## 📞 Support

For issues and questions:
- Open an issue on GitHub
- Check the troubleshooting section

## 🔗 Links

- [Rclone Documentation](https://rclone.org/docs/)
- [Google Drive API Limits](https://developers.google.com/drive/api/guides/limits)

---

**Made with ❤️ for efficient Google Drive uploads**
