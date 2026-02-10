#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import subprocess
import re
import os
import base64
import html
import time
from datetime import datetime
from collections import defaultdict

# 认证配置 - 支持环境变量
USERNAME = os.environ.get('MONITOR_USERNAME', 'jdyyds')
PASSWORD = os.environ.get('MONITOR_PASSWORD', 'f15015699065')

# 安全配置
DEBUG_MODE = os.environ.get('DEBUG_MODE', 'false').lower() == 'true'
RATE_LIMIT_REQUESTS = 60  # 每分钟最多请求数
RATE_LIMIT_WINDOW = 60    # 时间窗口（秒）

# 请求频率限制
request_counts = defaultdict(list)

class UploadMonitorHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        # 速率限制检查
        if not self.check_rate_limit():
            self.send_error(429, "Too Many Requests")
            return
        
        # 检查认证
        if not self.check_auth():
            self.send_auth_request()
            return
        
        if self.path == '/':
            self.path = '/upload-monitor.html'
            return SimpleHTTPRequestHandler.do_GET(self)
        
        elif self.path == '/api/upload-status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            # 移除 CORS 头，只允许同域访问
            # self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            data = self.get_upload_status()
            self.wfile.write(json.dumps(data, ensure_ascii=False).encode('utf-8'))
        
        else:
            return SimpleHTTPRequestHandler.do_GET(self)
    
    def check_rate_limit(self):
        """检查请求频率限制"""
        client_ip = self.client_address[0]
        current_time = time.time()
        
        # 清理过期记录
        request_counts[client_ip] = [
            t for t in request_counts[client_ip]
            if current_time - t < RATE_LIMIT_WINDOW
        ]
        
        # 检查是否超限
        if len(request_counts[client_ip]) >= RATE_LIMIT_REQUESTS:
            return False
        
        # 记录本次请求
        request_counts[client_ip].append(current_time)
        return True
    
    def check_auth(self):
        """检查 HTTP Basic Auth"""
        auth_header = self.headers.get('Authorization')
        if auth_header is None:
            return False
        
        try:
            auth_type, auth_string = auth_header.split(' ', 1)
            if auth_type.lower() != 'basic':
                return False
            
            decoded = base64.b64decode(auth_string).decode('utf-8')
            username, password = decoded.split(':', 1)
            
            return username == USERNAME and password == PASSWORD
        except:
            return False
    
    def send_auth_request(self):
        """发送 401 要求认证"""
        self.send_response(401)
        self.send_header('WWW-Authenticate', 'Basic realm="Google Drive Upload Monitor"')
        self.send_header('Content-type', 'text/html; charset=utf-8')
        self.end_headers()
        
        html_content = '''
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>需要认证</title>
            <style>
                body {
                    font-family: Arial, sans-serif;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                }
                .auth-box {
                    background: white;
                    padding: 40px;
                    border-radius: 10px;
                    box-shadow: 0 4px 6px rgba(0,0,0,0.1);
                    text-align: center;
                }
                h1 {
                    color: #333;
                    margin-bottom: 20px;
                }
                p {
                    color: #666;
                }
            </style>
        </head>
        <body>
            <div class="auth-box">
                <h1>🔒 需要认证</h1>
                <p>请输入用户名和密码访问监控页面</p>
            </div>
        </body>
        </html>
        '''
        self.wfile.write(html_content.encode('utf-8'))
    
    def log_message(self, format, *args):
        """自定义日志格式"""
        if DEBUG_MODE:
            super().log_message(format, *args)
    
    def sanitize_path(self, file_path):
        """清理和验证文件路径，防止路径遍历"""
        # 移除危险字符
        file_path = file_path.replace('..', '').replace('~', '')
        # 规范化路径
        file_path = os.path.normpath(file_path)
        # 移除开头的 /
        file_path = file_path.lstrip('/')
        return file_path
    
    def escape_html(self, text):
        """转义 HTML 特殊字符，防止 XSS"""
        return html.escape(str(text))
    
    def get_upload_status(self):
        try:
            log_file = '/var/log/rclone-gdrive.log'
            cache_dir = '/root/.cache/rclone/vfs/'
            
            # 获取缓存大小
            cache_size_bytes = 0
            try:
                result = subprocess.run(
                    ['du', '-sb', cache_dir],
                    capture_output=True,
                    text=True,
                    timeout=3
                )
                if result.returncode == 0:
                    cache_size_bytes = int(result.stdout.split()[0])
            except:
                pass
            
            # 优化：只读取最近的日志（最后 2000 行 + 所有 upload succeeded）
            # 1. 读取所有 upload succeeded（用于已完成列表）
            result_completed = subprocess.run(
                ['grep', 'upload succeeded', log_file],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            # 2. 读取最近 2000 行（用于速度和队列信息）
            result_recent = subprocess.run(
                ['tail', '-2000', log_file],
                capture_output=True,
                text=True,
                timeout=5
            )
            
            recent_lines = result_recent.stdout.strip().split('\n')
            completed_lines = result_completed.stdout.strip().split('\n') if result_completed.stdout else []
            
            uploading_files = {}
            pending_files = {}
            completed_files = {}
            upload_speed = '0 B/s'
            daily_uploaded = 0
            
            # 解析今日日期
            today = datetime.now().strftime('%Y/%m/%d')
            
            # === 1. 解析最近日志（速度、正在上传、排队） ===
            # 第一遍：收集正在上传的文件
            for line in recent_lines:
                # 正在传输的文件（从 Transferring 行解析）
                if line.strip().startswith('*') and '%' in line and '/s' in line:
                    match = re.search(r'\*\s+(.+?):\s+(\d+)%\s+/([\d.]+[KMGT]i)', line)
                    if match:
                        file_path = self.sanitize_path(match.group(1).strip())
                        file_name = os.path.basename(file_path)
                        # XSS 防护：转义文件名
                        file_name = self.escape_html(file_name)
                        file_path = self.escape_html(file_path)
                        
                        percent = match.group(2)
                        total_size = match.group(3)
                        
                        # 提取速度
                        speed_match = re.search(r'([\d.]+\s*[KMGT]i)/s', line)
                        file_speed = speed_match.group(1) + '/s' if speed_match else ''
                        
                        # 计算剩余时间
                        eta = ''
                        if speed_match and percent:
                            try:
                                total_bytes = self.parse_size_to_bytes(total_size + 'B')
                                speed_bytes = self.parse_size_to_bytes(speed_match.group(1) + 'B')
                                percent_int = int(percent)
                                
                                if speed_bytes > 0 and percent_int < 100:
                                    remaining_bytes = total_bytes * (100 - percent_int) / 100
                                    remaining_seconds = int(remaining_bytes / speed_bytes)
                                    eta = self.format_time(remaining_seconds)
                            except:
                                pass
                        
                        uploading_files[file_name] = {
                            'name': file_name,
                            'path': file_path,
                            'status': 'uploading',
                            'statusText': '🔄 正在上传',
                            'size': total_size,
                            'sizeBytes': self.parse_size_to_bytes(total_size + 'B'),
                            'speed': file_speed,
                            'percent': percent,
                            'eta': eta
                        }
            
            # 第二遍：收集排队和速度信息
            for line in recent_lines:
                # 上传速度
                if 'Transferred:' in line and 'ETA' in line:
                    speed_match = re.search(r'([\d.]+\s*[KMGT]i?B)/s', line)
                    if speed_match:
                        upload_speed = speed_match.group(1) + '/s'
                
                # 排队上传
                if 'queuing for upload' in line:
                    match = re.search(r'(.+?): vfs cache: queuing for upload', line)
                    if match:
                        file_path = self.sanitize_path(match.group(1).split('INFO  : ')[-1])
                        file_name = os.path.basename(file_path)
                        
                        # 检查是否正在上传
                        is_uploading = False
                        for uploading_name in uploading_files.keys():
                            if '…' in uploading_name:
                                suffix = uploading_name.split('…')[-1]
                                if file_name.endswith(suffix):
                                    is_uploading = True
                                    break
                            elif uploading_name == file_name:
                                is_uploading = True
                                break
                        
                        if not is_uploading:
                            # XSS 防护
                            file_name = self.escape_html(file_name)
                            file_path = self.escape_html(file_path)
                            
                            file_size = self.get_file_size(file_path)
                            pending_files[file_name] = {
                                'name': file_name,
                                'path': file_path,
                                'status': 'pending',
                                'statusText': '⏳ 等待上传',
                                'size': file_size,
                                'sizeBytes': self.parse_size_to_bytes(file_size)
                            }
            
            # === 2. 解析已完成文件 ===
            for line in completed_lines:
                if 'upload succeeded' in line or 'Copied (new)' in line:
                    file_time = self.extract_time(line)
                    if not file_time.startswith(today):
                        continue
                    
                    match = re.search(r'(.+?): (vfs cache: upload succeeded|Copied)', line)
                    if match:
                        file_path = self.sanitize_path(match.group(1).split('INFO  : ')[-1])
                        file_name = os.path.basename(file_path)
                        # XSS 防护
                        file_name = self.escape_html(file_name)
                        file_path = self.escape_html(file_path)
                        
                        file_size = self.get_file_size(file_path)
                        
                        completed_files[file_name] = {
                            'name': file_name,
                            'path': file_path,
                            'status': 'completed',
                            'statusText': '✅ 已完成',
                            'time': file_time,
                            'size': file_size
                        }
                        
                        size_bytes = self.parse_size_to_bytes(file_size)
                        daily_uploaded += size_bytes
            
            # 添加正在上传文件的已上传部分
            for file in uploading_files.values():
                try:
                    total_bytes = file.get('sizeBytes', 0)
                    percent = int(file.get('percent', 0))
                    uploaded_bytes = int(total_bytes * percent / 100)
                    daily_uploaded += uploaded_bytes
                except:
                    pass
            
            # 获取缓存状态
            cache_info = self.get_cache_info(recent_lines)
            
            # 修正统计数字
            uploading = len(uploading_files)
            pending = len(pending_files)
            total_size = cache_info.get('total_size', '0 B')
            
            # 构建文件列表
            uploading_list = sorted(
                uploading_files.values(),
                key=lambda x: x.get('sizeBytes', 0),
                reverse=True
            )
            
            uploading_names = set(f['name'] for f in uploading_list)
            pending_list = sorted(
                [f for f in pending_files.values() if f['name'] not in uploading_names],
                key=lambda x: x.get('sizeBytes', 0),
                reverse=True
            )[:50]
            
            completed_list = sorted(
                completed_files.values(),
                key=lambda x: x.get('time', ''),
                reverse=True
            )[:100]
            
            # 计算进度
            upload_progress = self.calculate_progress(cache_info)
            
            # 计算每日额度
            daily_quota_gb = 750
            daily_used_gb = daily_uploaded / (1024**3)
            daily_percent = (daily_used_gb / daily_quota_gb) * 100
            
            # 格式化缓存大小
            cache_size = self.format_size(cache_size_bytes)
            
            return {
                'uploading': uploading,
                'pending': pending,
                'completedTotal': len(completed_files),
                'totalSize': total_size,
                'uploadSpeed': upload_speed,
                'uploadProgress': upload_progress,
                'cacheSize': cache_size,
                'cacheSizeBytes': cache_size_bytes,
                'dailyQuota': {
                    'total': daily_quota_gb,
                    'used': round(daily_used_gb, 2),
                    'remaining': round(daily_quota_gb - daily_used_gb, 2),
                    'percent': round(daily_percent, 1)
                },
                'uploadingFiles': uploading_list,
                'pendingFiles': pending_list,
                'completedFiles': completed_list
            }
        
        except Exception as e:
            # 生产模式隐藏详细错误
            if DEBUG_MODE:
                print(f"Error: {e}")
                import traceback
                traceback.print_exc()
            
            return {
                'uploading': 0,
                'pending': 0,
                'completedTotal': 0,
                'totalSize': '0 B',
                'uploadSpeed': '0 B/s',
                'uploadProgress': 0,
                'cacheSize': '0 B',
                'cacheSizeBytes': 0,
                'dailyQuota': {'total': 750, 'used': 0, 'remaining': 750, 'percent': 0},
                'uploadingFiles': [],
                'pendingFiles': [],
                'completedFiles': [],
                'error': 'Internal server error' if not DEBUG_MODE else str(e)
            }
    
    def get_cache_info(self, log_lines):
        """解析 vfs cache 信息"""
        for line in reversed(log_lines):
            if 'vfs cache: cleaned' in line:
                match = re.search(
                    r'objects (\d+).*?in use (\d+).*?to upload (\d+).*?uploading (\d+).*?total size ([\d.]+\s*\w+)',
                    line
                )
                if match:
                    return {
                        'objects': int(match.group(1)),
                        'in_use': int(match.group(2)),
                        'to_upload': int(match.group(3)),
                        'uploading': int(match.group(4)),
                        'total_size': match.group(5)
                    }
        return {}
    
    def extract_time(self, line):
        """提取日志时间"""
        match = re.search(r'(\d{4}/\d{2}/\d{2} \d{2}:\d{2}:\d{2})', line)
        if match:
            return match.group(1)
        return ''
    
    def get_file_size(self, file_path):
        """获取本地文件大小（带路径验证）"""
        try:
            # 路径验证
            base_path = "/data/clouddrive/gdrive"
            full_path = os.path.join(base_path, file_path)
            full_path = os.path.normpath(full_path)
            
            # 确保路径在允许的目录内
            if not full_path.startswith(base_path):
                return ''
            
            if os.path.exists(full_path):
                size = os.path.getsize(full_path)
                return self.format_size(size)
        except:
            pass
        return ''
    
    def parse_size_to_bytes(self, size_str):
        """将大小字符串转换为字节数"""
        if not size_str:
            return 0
        try:
            match = re.match(r'([\d.]+)\s*([KMGT]?i?B)', size_str)
            if match:
                value = float(match.group(1))
                unit = match.group(2)
                
                multipliers = {
                    'B': 1,
                    'KB': 1024, 'KiB': 1024,
                    'MB': 1024**2, 'MiB': 1024**2,
                    'GB': 1024**3, 'GiB': 1024**3,
                    'TB': 1024**4, 'TiB': 1024**4
                }
                return int(value * multipliers.get(unit, 1))
        except:
            pass
        return 0
    
    def format_size(self, bytes):
        """格式化文件大小"""
        if bytes == 0:
            return '0 B'
        k = 1024
        sizes = ['B', 'KB', 'MB', 'GB', 'TB']
        i = 0
        while bytes >= k and i < len(sizes) - 1:
            bytes /= k
            i += 1
        return f"{bytes:.2f} {sizes[i]}"
    
    def format_time(self, seconds):
        """格式化时间"""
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
    
    def calculate_progress(self, cache_info):
        """计算上传进度"""
        uploading = cache_info.get('uploading', 0)
        to_upload = cache_info.get('to_upload', 0)
        objects = cache_info.get('objects', 0)
        
        if objects == 0:
            return 100
        
        uploaded = objects - uploading - to_upload
        if uploaded < 0:
            uploaded = 0
        
        progress = (uploaded / objects) * 100 if objects > 0 else 100
        return round(progress, 1)

def run_server(port=8888):
    os.chdir('/tmp')
    server_address = ('', port)
    httpd = HTTPServer(server_address, UploadMonitorHandler)
    print(f'🚀 上传监控服务已启动: http://0.0.0.0:{port}')
    print(f'📊 访问地址: http://54.37.81.236:{port}')
    print(f'🔒 认证已启用: 用户名 {USERNAME}')
    print(f'🛡️  安全模式: {"调试" if DEBUG_MODE else "生产"}')
    print(f'⏱️  速率限制: {RATE_LIMIT_REQUESTS} 请求/分钟')
    print('按 Ctrl+C 停止服务')
    httpd.serve_forever()

if __name__ == '__main__':
    run_server()
