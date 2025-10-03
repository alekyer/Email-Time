# Mini Inbox (Windows Desktop, Python)

Outlook is too bulky? Windows widgets are messy and attack you with hundreds of random ads? If the answer to these questions is YES, then welcome to my boat! This is a small always-on-top Gmail panel that sits at the top-right of your desktop. System-tray toggle, and refreshes every 90s (Or set it yourself!).

## 1) Enable Gmail API + OAuth

1. Go to Google Cloud Console → APIs & Services.
2. Create a project → Enable **Gmail API**.
3. **Credentials → Create Credentials → OAuth client ID**
   - Application type: **Desktop app**
4. Download the JSON as `client_secret.json` into this folder.
5. (First run will open your browser to authorize; token stored in `token.json`.)

## 2) Install & Run

```bash
python -m venv .venv
. .venv/Scripts/activate         # Windows PowerShell
pip install -r requirements.txt
python app.py
```

## 3) Use

- Window appears top-right, stays on top.
- Click **Refresh** or wait ~90s for auto-refresh.
- Click **Open in Gmail** to jump to the thread in your browser.
- Use the **system tray icon** → “Show / Hide” to toggle.

## Notes

- Query is set to `in:inbox` in `app.py`. Change to `is:unread` if you only want unread.
- This is a read-only viewer (scope: `gmail.readonly`).
- You can resize and drag the panel; it’ll keep the always-on-top flag.
- If you chose to modify/branch from this project, please be careful not to publish any sensitive info (API keys, etc.)!