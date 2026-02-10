# Security Policy

## Supported Versions

| Version | Supported          |
| ------- | ------------------ |
| 1.2.x   | :white_check_mark: |
| 1.1.x   | :x:                |
| 1.0.x   | :x:                |

## Security Features (v1.2)

### ✅ Implemented

1. **Authentication**
   - HTTP Basic Auth
   - Environment variable support for credentials
   - `MONITOR_USERNAME` and `MONITOR_PASSWORD`

2. **Rate Limiting**
   - 60 requests per minute per IP
   - Prevents DDoS attacks
   - Configurable via `RATE_LIMIT_REQUESTS`

3. **Path Traversal Protection**
   - Path sanitization with `os.path.normpath`
   - Removes `..` and `~` characters
   - Validates paths within allowed directory

4. **XSS Protection**
   - HTML escaping for all user data
   - Uses `html.escape()` for file names and paths
   - Prevents script injection

5. **Information Disclosure Prevention**
   - Production mode hides detailed errors
   - Debug mode controlled by `DEBUG_MODE` env var
   - Minimal logging in production

6. **Command Injection Protection**
   - Uses list arguments for subprocess
   - No string concatenation
   - Timeout protection (5 seconds)

7. **CORS Security**
   - Removed wildcard CORS header
   - Same-origin policy enforced

### ⚠️ Recommendations

1. **Use HTTPS**
   - Deploy behind nginx/Apache with SSL
   - Use Let's Encrypt for free certificates

2. **Strong Passwords**
   - Use complex passwords (16+ characters)
   - Store in environment variables, not code

3. **Firewall Rules**
   - Restrict access to trusted IPs
   - Use VPN for remote access

4. **Regular Updates**
   - Keep Python and dependencies updated
   - Monitor security advisories

## Configuration

### Environment Variables

```bash
# Authentication
export MONITOR_USERNAME="your_username"
export MONITOR_PASSWORD="your_secure_password"

# Debug mode (default: false)
export DEBUG_MODE="false"

# Rate limiting (default: 60 requests/minute)
export RATE_LIMIT_REQUESTS="60"
```

### Systemd Service

```ini
[Service]
Environment="MONITOR_USERNAME=admin"
Environment="MONITOR_PASSWORD=your_secure_password"
Environment="DEBUG_MODE=false"
```

## Reporting a Vulnerability

If you discover a security vulnerability, please:

1. **Do NOT** open a public issue
2. Email the maintainer directly
3. Include:
   - Description of the vulnerability
   - Steps to reproduce
   - Potential impact
   - Suggested fix (if any)

We will respond within 48 hours and work on a fix.

## Security Audit Log

### v1.2 (2026-02-10)
- ✅ Added rate limiting (60 req/min)
- ✅ Implemented path traversal protection
- ✅ Added XSS protection with HTML escaping
- ✅ Removed wildcard CORS header
- ✅ Added environment variable support
- ✅ Implemented debug/production modes
- ✅ Enhanced error handling

### v1.1 (2026-02-10)
- ⚠️ No security features
- ⚠️ Hardcoded credentials
- ⚠️ No rate limiting
- ⚠️ No XSS protection

## Best Practices

1. **Never commit credentials** to version control
2. **Use environment variables** for sensitive data
3. **Enable HTTPS** in production
4. **Restrict network access** with firewall
5. **Monitor logs** for suspicious activity
6. **Update regularly** to get security patches

## License

This security policy is part of the Google Drive Upload Monitor project and is licensed under MIT License.
