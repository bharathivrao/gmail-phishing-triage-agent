# Gmail Phishing Triage Agent

Local-first Gmail phishing triage agent powered by the Gmail API and Ollama.

This project connects to a user's Gmail account through Google's OAuth flow, reads unread inbox messages, extracts useful security signals, classifies each message locally with an Ollama model, and applies Gmail labels such as `AI/Phishing Suspected`, `AI/Review`, `AI/Spam`, or `AI/Safe`.

> This tool is a phishing triage assistant. It is not a replacement for Gmail's built-in protections or human review.

## Why this project exists

Gmail already has spam filtering, but phishing and suspicious messages can still require manual review. This project demonstrates a safe, local-first AI workflow that:

- keeps classification local when Ollama is running on the user's machine
- avoids destructive email actions
- applies labels instead of deleting, archiving, or replying
- provides a useful portfolio project for AI agents, backend automation, OAuth, and email security workflows

## Features

- Reads unread Gmail inbox messages
- Extracts sender, recipient, subject, snippet, body text, and URLs
- Classifies messages locally using Ollama
- Supports structured classifications:
  - `SAFE`
  - `SPAM`
  - `PHISHING`
  - `REVIEW`
- Applies Gmail labels
- Supports dry-run mode
- Adds an `AI/Processed` label to avoid repeatedly processing the same unread message
- Keeps secrets and OAuth tokens out of the repository
- Uses conservative safety behavior: when unsure, classify as `REVIEW`

## How it works

```text
Gmail API
   ↓
Python Gmail Client
   ↓
Email Parser
   ↓
Ollama Classifier
   ↓
Label Manager
   ↓
Gmail Labels
```

## Project structure

```text
gmail-phishing-triage-agent/
├── README.md
├── .gitignore
├── .env.example
├── requirements.txt
├── credentials.json          # local only, do not commit
├── token.json                # local only, do not commit
├── src/
│   ├── main.py
│   ├── config.py
│   ├── gmail_client.py
│   ├── email_parser.py
│   ├── ollama_classifier.py
│   └── label_manager.py
├── prompts/
│   └── phishing_classifier_prompt.txt
├── examples/
│   └── sample_email_redacted.json
└── tests/
    ├── test_email_parser.py
    └── test_ollama_classifier.py
```

## Prerequisites

- Python 3.10+
- A Gmail account
- A Google Cloud project
- Gmail API enabled in that Google Cloud project
- OAuth Desktop client credentials from Google Cloud
- Ollama installed locally
- A local Ollama model, such as `llama3.2`

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/gmail-phishing-triage-agent.git
cd gmail-phishing-triage-agent
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

Example `requirements.txt`:

```txt
google-api-python-client
google-auth-httplib2
google-auth-oauthlib
requests
python-dotenv
beautifulsoup4
```

### 4. Install and start Ollama

Pull a model:

```bash
ollama pull llama3.2
```

Confirm Ollama is available:

```bash
ollama list
```

If needed, start Ollama:

```bash
ollama serve
```

By default, the app expects Ollama at:

```text
http://localhost:11434
```

### 5. Configure Google Cloud

In Google Cloud Console:

```text
APIs & Services
→ Library
→ Search for "Gmail API"
→ Enable Gmail API
```

Then create OAuth credentials:

```text
APIs & Services
→ Credentials
→ Create OAuth client ID
→ Application type: Desktop app
→ Download JSON
```

Rename the downloaded file to:

```text
credentials.json
```

Place it in the project root:

```text
gmail-phishing-triage-agent/
├── credentials.json
├── src/
└── README.md
```

### 6. Configure OAuth consent

For personal Gmail/testing:

```text
OAuth consent screen / Google Auth Platform
→ Audience
→ External
→ Add your Gmail address as a test user
```

If the app is set to `Internal`, only users inside that Google Workspace organization can use it.

### 7. Create `.env`

Copy the example file:

```bash
cp .env.example .env
```

Example `.env`:

```env
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2
MAX_EMAILS=5
DRY_RUN=true
```

Keep `DRY_RUN=true` until you have reviewed the output.

## Running the app

Run:

```bash
python -m src.main
```

The first run opens a browser window for Google OAuth authorization. After successful login, the app creates:

```text
token.json
```

Do not commit this file.

## Expected dry-run output

With `DRY_RUN=true`, the app should print something like:

```text
Starting Gmail phishing triage agent...
DRY_RUN=True
Found 5 unread messages.

================================================================================
From: Example Sender <sender@example.com>
Subject: Account security alert
Classification: REVIEW
Risk score: 65
Reasons: ['Urgent account language', 'Contains login-related request']
DRY RUN: Would apply label: AI/Review
DRY RUN: Would apply label: AI/Processed
```

In dry-run mode, the app does not modify Gmail.

## Turning on Gmail labels

After reviewing dry-run output, update `.env`:

```env
DRY_RUN=false
```

Run again:

```bash
python -m src.main
```

The app will apply labels only. It will not delete, archive, mark as read, or reply to messages.

## Gmail labels used

The agent applies these labels:

```text
AI/Safe
AI/Spam
AI/Phishing Suspected
AI/Review
AI/Processed
```

`AI/Processed` is used to avoid repeatedly processing the same unread inbox message.

A recommended Gmail query is:

```text
is:unread -label:AI/Processed
```

## Safety instructions

This project is intended to assist with phishing triage, not to make final security decisions. Treat every model result as advisory and review suspicious messages manually.

### Safe operating mode

- Keep `DRY_RUN=true` until you have reviewed the output on known test messages.
- Start with a small `MAX_EMAILS` value, such as `5`, before processing larger batches.
- Confirm the labels that would be applied before setting `DRY_RUN=false`.
- Run the agent from a trusted local machine only.
- Stop the agent if it labels messages unexpectedly or returns malformed classifications.
- Keep the first version label-only.

### Gmail action safeguards

The agent must not perform destructive or high-risk actions in v1.

Allowed actions:

- Read unread inbox messages
- Extract message text and URLs
- Classify message risk
- Apply Gmail labels

Not allowed in v1:

- Delete emails
- Archive emails
- Mark emails as read
- Mark emails as spam
- Send replies
- Forward messages
- Download attachments automatically
- Click or open URLs
- Block senders
- Create allowlists automatically
- Report messages automatically
- Change Gmail account settings

### Manual review rules

- Review `AI/Phishing Suspected` and `AI/Review` messages manually before taking action.
- Do not click links directly from suspicious emails.
- Do not open unexpected attachments from suspicious emails.
- Do not enter passwords, MFA codes, recovery codes, payment details, or personal data after following a link from email.
- Verify sensitive requests through a separate trusted channel, such as a known phone number, bookmarked website, or official app.
- Treat urgent payment requests, credential requests, account lock warnings, invoice changes, and MFA/OTP requests as high risk.

### Model safety

- The model can produce false positives and false negatives.
- If the model is unsure, the intended behavior is to choose `REVIEW`.
- Model output is untrusted data.
- Do not wire model output directly to destructive actions.
- Do not let the model send replies, forward messages, download attachments, approve payments, reset passwords, or change account settings.
- Do not add automated deletion, reporting, blocking, or allowlisting without a separate human approval step.

### Data privacy

- Email sender, recipient, subject, snippet, body text, and extracted URLs are sent to the configured Ollama endpoint.
- By default, `OLLAMA_BASE_URL=http://localhost:11434`, so classification is local if Ollama is running locally.
- If `OLLAMA_BASE_URL` points to a remote server, email content may leave your machine.
- Do not process real email data with a remote or shared Ollama server unless you have permission to send that data there.
- Avoid storing logs that contain sensitive email content.
- Use redacted sample emails for tests and examples.
- Do not commit screenshots or logs that contain real email content.

### Credential safety

- Use your own Google Cloud OAuth Desktop client.
- Keep Gmail OAuth credentials local to your machine.
- Do not commit `credentials.json`, `token.json`, `.env`, or real email data.
- If credentials are accidentally committed, revoke or rotate them immediately in Google Cloud Console.
- Use the minimum Gmail scope needed for this project.
- The current code uses `gmail.modify` because it reads messages and applies labels.
- Do not share generated OAuth tokens between users or machines.
- Do not publish your own OAuth client secret in this repository.

### Development safeguards

- Test parser and classifier changes with redacted fixtures before running against a real mailbox.
- Keep prompt changes conservative: when evidence is ambiguous, prefer `REVIEW`.
- Keep classification labels separate from Gmail system labels and important personal workflow labels.
- Do not expand Gmail permissions unless the new behavior explicitly requires it and is documented.
- Review any change that modifies label application, removes labels, deletes messages, marks messages as read, downloads attachments, or sends mail.

## Recommended `.gitignore`

```gitignore
.venv/
__pycache__/
.env
credentials.json
token.json
*.sqlite3
logs/
.DS_Store
.pytest_cache/
```

## Public repository guidance

This repository should include code and redacted examples only.

Do commit:

- `README.md`
- `.env.example`
- `.gitignore`
- `requirements.txt`
- source files under `src/`
- redacted test fixtures
- redacted sample emails

Do not commit:

- `credentials.json`
- `token.json`
- `.env`
- real email data
- full email logs
- screenshots of real Gmail messages
- OAuth client secrets
- database files containing email content

Each user must create their own Google Cloud OAuth Desktop client and provide their own local `credentials.json`.

## Troubleshooting

### `Missing credentials.json`

Download OAuth Desktop app credentials from Google Cloud Console, rename the file to `credentials.json`, and place it in the project root.

### `redirect_uri_mismatch`

This usually means you created a Web application OAuth client instead of a Desktop app OAuth client. Create a new OAuth client with application type `Desktop app`.

### `Access blocked: app can only be used within its organization`

The OAuth app is probably configured as `Internal`. For personal Gmail testing, use `External` and add your Gmail address as a test user.

### `Gmail API has not been used in project before or it is disabled`

Enable Gmail API in the same Google Cloud project that created your `credentials.json`.

### Ollama connection refused

Make sure Ollama is running and `OLLAMA_BASE_URL` is correct.

```bash
ollama serve
```

### Model not found

Pull the configured model:

```bash
ollama pull llama3.2
```

### Model returns invalid JSON

Keep the fallback behavior as `REVIEW`, reduce the prompt size, and use a model that follows structured output better.

## Limitations

- This tool does not replace Gmail's built-in security protections.
- This tool does not guarantee detection of all phishing, spam, malware, business email compromise, or social engineering attempts.
- URL extraction and body parsing may miss hidden, redirected, shortened, image-based, or attachment-only threats.
- Local model quality depends on the selected Ollama model and prompt behavior.
- Some legitimate security emails may look suspicious and be classified as `REVIEW` or `PHISHING`.
- Some phishing messages may look harmless and be classified incorrectly.

## Roadmap

Potential future improvements:

- Add local audit logging without storing full message bodies
- Add redacted test fixtures
- Add unit tests for parser and classifier response handling
- Add a small CLI mode, for example `--dry-run` and `--max-emails`
- Add confidence thresholds
- Add sender domain and reply-to mismatch checks
- Add URL domain extraction and suspicious short-link detection
- Add optional local dashboard
- Add GitHub Actions for tests only, not Gmail access

## Security disclaimer

This tool is provided for educational and personal productivity purposes. It may produce incorrect classifications. Always review suspicious emails manually and follow your organization's security policies when handling suspected phishing messages.
