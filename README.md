# ☀️ Personal AI Secretary MVP (Serverless)

A production-quality personal assistant that runs entirely serverless using a scheduled **GitHub Actions** workflow. Every morning, it fetches your unread emails, trending GitHub repositories, and AI/IT news, summarizes them using the **Groq API**, and sends a structured briefing to your **Email** via SMTP.

---

## 🏗️ System Architecture

```
GitHub Actions (Cron job: 07:00 AM UTC+7 / Asia/Ho_Chi_Minh)
  ├── 1. runs python runner
  └── 2. executes collectors
        ├── Gmail API (Fetches unread emails)
        ├── GitHub Search API (Fetches general & AI trending repos)
        └── RSS Feeds (Parses HN, TechCrunch AI, InfoQ, OpenAI)
              └── 3. passes raw context to Groq Summarizer
                    └── 4. delivers morning briefing via Email (SMTP HTML format)
```

No active servers, virtual machines, or databases are required.

---

## 📋 Directory Structure

```
ai-secretary/
 ├── main.py                    # Pipeline coordinator
 ├── requirements.txt           # Project dependencies
 ├── config.py                  # Environment & settings loader
 ├── services/
 │    ├── gmail_service.py      # Gmail API authentication & parser
 │    ├── github_service.py     # GitHub Search API wrapper
 │    ├── news_service.py       # RSS Feed parser
 │    ├── ai_service.py         # Groq LLM summarizer
 │    └── email_service.py      # Email delivery via SMTP (SSL)
 ├── prompts/
 │    └── briefing_prompt.txt   # Prompt styling rules
 ├── tools/
 │    └── gmail_auth_helper.py  # Local helper for Gmail OAuth
 ├── .github/workflows/
 │    └── daily.yml             # Scheduled GitHub workflow
 └── README.md                  # Setup guide
```

---

## 🚀 Setup Guide

### Step 1: Setup Gmail SMTP & App Password

To send emails from your Gmail account via SMTP, you must configure a Google App Password:

1. Go to your [Google Account settings](https://myaccount.google.com/).
2. Navigate to **Security** in the left sidebar.
3. Under "How you sign in to Google," make sure **2-Step Verification** is turned on.
4. Click on **2-Step Verification**, scroll down to the bottom, and select **App passwords**.
5. Enter a name for the app (e.g., `AI Secretary`) and click **Create**.
6. Copy the generated 16-character password (e.g., `abcd efgh ijkl mnop`). This will be your `GMAIL_APP_PASSWORD`.
7. Your Gmail username (e.g., `yourname@gmail.com`) will be your `GMAIL_USER`.

### Step 2: Configure Google Cloud & Gmail API (for reading emails)

To read emails securely without password logins, we use OAuth 2.0.

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create a new project named `ai-secretary`.
3. In the left menu, search for **Gmail API** and click **Enable**.
4. Configure the **OAuth Consent Screen**:
   - Select User Type: **External**.
   - Fill in App Name, User Support Email, and Developer Contact Info. Click save.
   - Set the Publishing Status to **Testing**.
   - Add your own email address as a **Test User** (mandatory when in testing status).
5. Create Credentials:
   - Go to the **Credentials** tab, click **+ Create Credentials**, and select **OAuth Client ID**.
   - Select Application Type: **Web application** (or **Desktop App**).
   - Add `http://localhost` as an **Authorized redirect URI**.
   - Copy your **Client ID** and **Client Secret**.

### Step 3: Generate the Gmail Refresh Token

Run the OAuth helper locally once to authorize your app to read emails:

1. Clone this repository and install requirements:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the helper script:
   ```bash
   python tools/gmail_auth_helper.py
   ```
3. Enter your Gmail Client ID and Client Secret when prompted.
4. A browser window will open asking you to authenticate. Log in with your test Gmail account.
5. Grant permissions and return to the terminal. Copy the printed `GMAIL_REFRESH_TOKEN`.

### Step 4: Obtain Groq API Key

1. Visit [Groq Console](https://console.groq.com/).
2. Navigate to **API Keys** and click **Create API Key**.
3. Copy the key (e.g., `gsk_...`).

### Step 5: Configure GitHub Secrets

1. Go to your GitHub Repository's settings page.
2. In the left panel, navigate to **Secrets and variables** > **Actions**.
3. Create the following **Repository Secrets**:
   - `GROQ_API_KEY`: Your Groq API key.
   - `GMAIL_USER`: Your Gmail address (e.g., `yourname@gmail.com`).
   - `GMAIL_APP_PASSWORD`: The 16-character Google App Password generated in Step 1.
   - `GMAIL_CLIENT_ID`: Your Gmail Client ID.
   - `GMAIL_CLIENT_SECRET`: Your Gmail Client Secret.
   - `GMAIL_REFRESH_TOKEN`: Your Gmail OAuth Refresh Token.

The workflow will run automatically every day at 07:00 AM UTC+7. You can also trigger it manually under the **Actions** tab of your repository.

---

## 🛠️ Local Testing & Verification

For local testing, create a file named `.env` in the root directory:

```env
GROQ_API_KEY=gsk_your_groq_api_key
GMAIL_USER=your_gmail_user@gmail.com
GMAIL_APP_PASSWORD=your_gmail_app_password
GMAIL_CLIENT_ID=your_gmail_client_id
GMAIL_CLIENT_SECRET=your_gmail_client_secret
GMAIL_REFRESH_TOKEN=your_gmail_refresh_token
```

To run a dry run (fetches data and prints the AI briefing to the console, does not send email):

```bash
python main.py --dry-run
```

To run a full local execution (delivers directly to your email):

```bash
python main.py
```

---

## 🔒 Security Notes

1. **GitHub Secrets Security**: All credentials are encrypted and stored securely by GitHub. They are never exposed in build logs or source code.
2. **Minimal Permissions**: The Gmail OAuth flow only requests the `gmail.readonly` scope. This ensures that even if keys are leaked, no one can send or delete emails on your behalf.
3. **SMTP App Password**: The `GMAIL_APP_PASSWORD` is custom-scoped to this SMTP login and is easily revocable in Google account settings without changing your master password.
4. **No Database Risk**: Since there is no database or web server, there are no open ports, SQL injection entry points, or data breach exposures.
