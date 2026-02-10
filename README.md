# Google Drive Upload Monitor

Real-time monitoring system for Google Drive uploads via rclone, with progress tracking, ETA calculation, and daily quota management.

![Version](https://img.shields.io/badge/version-1.1-blue)
![Python](https://img.shields.io/badge/python-3.x-green)
![License](https://img.shields.io/badge/license-MIT-orange)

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
