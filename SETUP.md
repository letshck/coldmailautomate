# Email Automation Setup Instructions

## Fixed Issues

Your code has been improved with the following fixes:

1. **Security**: Removed hardcoded credentials. Now uses `.env` file for storing sensitive data.
2. **Error Handling**: Added proper try-except blocks for SMTP connection and authentication.
3. **Validation**: Added checks for resume file existence and required CSV columns.
4. **Connection Management**: Uses finally block to ensure SMTP connection is closed.

## Setup Steps

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Create `.env` File
The `.env` file has been created for you. Edit it with your credentials:

```
EMAIL_ADDRESS=your_email@gmail.com
EMAIL_PASSWORD=your_app_password_here
```

### 3. Get Gmail App Password (IMPORTANT!)

Gmail no longer accepts regular passwords. You need an **App Password**:

1. Go to https://myaccount.google.com
2. Enable **2-Factor Authentication** (if not already enabled)
3. Go to Security → App Passwords
4. Select "Mail" and "Windows Computer"
5. Copy the generated password
6. Paste it as `EMAIL_PASSWORD` in your `.env` file

### 4. Verify Files
Before running, make sure you have:
- `ML+CYBERRESUME.pdf` in the same directory
- `list.csv` with columns: `contact_email` and `company`

### 5. Run the Script
```bash
python automate.py
```

## Important Notes

- **Never commit `.env` to Git** (already added to `.gitignore`)
- Each email sends with a 120-second delay to avoid rate limiting
- Check console output for success/failure messages
- If you see authentication errors, verify your App Password is correct
