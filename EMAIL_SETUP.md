# 📧 Email Configuration Guide

## Overview
AquaCont supports email verification and notifications via SMTP. By default, it runs in **mock mode** (emails are logged but not sent). Follow this guide to enable real email sending.

## Quick Setup

### 1. Choose an Email Provider

#### Option A: Gmail (Recommended for Testing)
- **Host**: `smtp.gmail.com`
- **Port**: `587`
- **Requires**: App Password (not your regular Gmail password)

#### Option B: SendGrid (Recommended for Production)
- **Host**: `smtp.sendgrid.net`
- **Port**: `587`
- **Requires**: API Key

#### Option C: Other Providers
- **Outlook/Hotmail**: `smtp-mail.outlook.com:587`
- **Yahoo**: `smtp.mail.yahoo.com:587`
- **Custom SMTP**: Use your own server

---

## Step-by-Step: Gmail Setup

### 1. Enable 2-Step Verification
1. Go to [Google Account Security](https://myaccount.google.com/security)
2. Enable **2-Step Verification**

### 2. Generate App Password
1. Go to [App Passwords](https://myaccount.google.com/apppasswords)
2. Select **Mail** and **Other (Custom name)**
3. Enter "AquaCont" as the name
4. Click **Generate**
5. Copy the 16-character password (remove spaces)

### 3. Configure AquaCont

Create or edit `.env` file in your project root:

```env
# Email Configuration
SMTP_ENABLED=True
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-16-char-app-password
SMTP_FROM=your-email@gmail.com
SMTP_FROM_NAME=AquaCont
```

### 4. Restart Application
```bash
python main.py
```

---

## Step-by-Step: SendGrid Setup

### 1. Create SendGrid Account
1. Sign up at [SendGrid.com](https://sendgrid.com/)
2. Verify your email address
3. Set up sender authentication

### 2. Generate API Key
1. Go to **Settings** → **API Keys**
2. Click **Create API Key**
3. Name it "AquaCont"
4. Select **Full Access** or **Mail Send** permission
5. Copy the API key

### 3. Configure AquaCont

```env
# Email Configuration
SMTP_ENABLED=True
SMTP_HOST=smtp.sendgrid.net
SMTP_PORT=587
SMTP_USER=apikey
SMTP_PASSWORD=your-sendgrid-api-key
SMTP_FROM=verified-sender@yourdomain.com
SMTP_FROM_NAME=AquaCont
```

---

## Testing Email Configuration

### 1. Test via API

```bash
# Send verification code
curl -X POST http://localhost:5000/api/v1/auth/send-verification \
  -H "Content-Type: application/json" \
  -d '{"email": "test@example.com"}'
```

### 2. Check Logs

Look for these log messages:
- **Mock Mode**: `[MOCK] Sending verification email to...`
- **SMTP Enabled**: `Verification email sent to...`
- **Error**: `Failed to send verification email...`

### 3. Common Issues

**Authentication Failed**
- Double-check SMTP_USER and SMTP_PASSWORD
- For Gmail, ensure you're using an App Password, not your regular password
- Verify 2-Step Verification is enabled

**Connection Timeout**
- Check firewall settings
- Verify SMTP_HOST and SMTP_PORT are correct
- Try port 465 (SSL) instead of 587 (TLS)

**Sender Not Verified** (SendGrid)
- Complete sender authentication in SendGrid dashboard
- Use a verified sender email address

---

## Email Templates

AquaCont sends beautifully formatted HTML emails with:
- **Verification Codes**: 6-digit codes with 15-minute expiry
- **Password Reset**: Secure reset links with 1-hour expiry
- **Responsive Design**: Works on all devices
- **Branded**: Uses your custom aquarium color palette

---

## Security Best Practices

### 1. Never Commit Credentials
- Keep `.env` file out of version control
- Use `.env.example` as a template only

### 2. Use App Passwords
- Never use your main email password
- Generate unique passwords for each application

### 3. Rotate Credentials
- Change SMTP passwords periodically
- Revoke unused app passwords

### 4. Monitor Usage
- Check email provider logs for suspicious activity
- Set up alerts for unusual sending patterns

---

## Production Deployment

### Environment Variables

Set these on your production server:

```bash
export SMTP_ENABLED=True
export SMTP_HOST=smtp.sendgrid.net
export SMTP_PORT=587
export SMTP_USER=apikey
export SMTP_PASSWORD=your-production-api-key
export SMTP_FROM=noreply@yourdomain.com
export SMTP_FROM_NAME="AquaCont"
```

### Rate Limiting

Consider implementing rate limiting for email endpoints to prevent abuse:
- Max 3 verification emails per email address per hour
- Max 5 password reset requests per IP per day

---

## Troubleshooting

### Enable Debug Logging

In `.env`:
```env
DEBUG=True
```

This will show detailed SMTP connection logs.

### Test SMTP Connection

```python
import smtplib

try:
    server = smtplib.SMTP('smtp.gmail.com', 587)
    server.starttls()
    server.login('your-email@gmail.com', 'your-app-password')
    print("✓ SMTP connection successful!")
    server.quit()
except Exception as e:
    print(f"✗ SMTP connection failed: {e}")
```

### Check Email Delivery

1. Check spam/junk folder
2. Verify sender email is not blacklisted
3. Check email provider's sending limits
4. Review bounce/rejection logs

---

## Support

For issues:
1. Check application logs
2. Verify `.env` configuration
3. Test SMTP credentials independently
4. Review email provider documentation

---

## Summary

✅ **Mock Mode** (Default): Emails logged, not sent  
✅ **SMTP Enabled**: Real emails sent via your provider  
✅ **HTML Templates**: Beautiful, responsive emails  
✅ **Secure**: App passwords, TLS encryption  
✅ **Production Ready**: Works with any SMTP provider
