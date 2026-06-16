# 🌐 Google MCP Server (Docs & Gmail Integration)

[![Python](https://img.shields.io/badge/python-3.8+-blue.svg?logo=python&logoColor=white)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.100.0+-009688.svg?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com)
[![Google APIs](https://img.shields.io/badge/Google%20APIs-v1-4285F4.svg?logo=google&logoColor=white)](https://developers.google.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A Model Context Protocol (MCP) gateway server built with FastAPI and Python, facilitating direct integration with **Google Docs** and **Gmail**. 

This server acts as a bridges between LLM clients and Google's Workspace APIs. It includes an **Interactive Terminal Approval flow** to prevent unauthorized actions and ensure complete control over API executions.

---

## 🗺️ System Interaction Flow

```mermaid
sequenceDiagram
    autonumber
    actor User as User/Agent
    participant API as FastAPI Gateway
    participant Term as Terminal Console
    participant Google as Google Workspace APIs

    User->>API: POST /append_to_doc OR /create_email_draft
    Note over API: Parse & validate request payload
    API->>Term: Print requested action & payload
    Term->>Term: Prompt: "Approve? (y/n)"
    alt User Approves (y)
        Term-->>API: Approved
        API->>Google: Authenticate & execute API call
        Google-->>API: Return response metadata
        API-->>User: status: "success" + details
    else User Rejects (n)
        Term-->>API: Rejected
        API-->>User: status: 403 Forbidden
    end
```

---

## 📁 Project Structure

```text
google-mcp-server/
├── server.py              → FastAPI application hosting the MCP API endpoints
├── auth.py                → OAuth 2.0 flow & credential handling (Google Auth)
├── docs_tool.py           → Google Docs API tool (markdown-aware appends)
├── gmail_tool.py          → Gmail API tool (draft composition)
├── get_token.py           → Console-friendly utility to run local OAuth flow
├── requirements.txt       → Project dependencies
├── deployment-plan.md     → Deployment blueprint for Railway or similar clouds
├── README.md              → Server setup & usage documentation
├── credentials.json       → OAuth Client Secret file (User-provided, NOT committed)
└── token.json             → Authorized user session token (Auto-generated, NOT committed)
```

---

## ⚙️ Features

1. **📝 Google Docs Tool (`/append_to_doc`)**: Appends formatted text (supports headers, bulleted lists, and bold markdown tags) to the end of a specified Google Document.
2. **✉️ Gmail Tool (`/create_email_draft`)**: Compiles and saves a draft email to Gmail containing specified recipients, subject lines, and body text.
3. **🔒 Interactive Terminal Approval**: Halts incoming requests, displays payload details in the terminal, and prompts the administrator (`y/n`) to allow or deny execution.
4. **🔑 Dynamic OAuth 2.0 Token Cache**: Authenticates using the Google OAuth client credentials. Session tokens are saved to `token.json` so user validation is only required once.
5. **☁️ Cloud-Ready Architecture**: Supports loading OAuth and User credentials from environment variables (`GOOGLE_CREDENTIALS_JSON` and `GOOGLE_TOKEN_JSON`), bypassing terminal confirmations automatically via `DISABLE_APPROVAL_CHECK` for production environments.

---

## 🚀 Setup & Execution

### 1. Install Dependencies

Clone this repository and install the required Python packages:

```bash
pip install -r requirements.txt
```

### 2. Configure Google Cloud Console Credentials

1. Go to the [Google Cloud Console](https://console.cloud.google.com/).
2. Create or select a project.
3. Go to **API & Services** > **Dashboard** and enable:
   - **Google Docs API**
   - **Gmail API**
4. Set up the **OAuth consent screen**:
   - Choose **External** or **Internal** user type.
   - Add testing users (your own email address) if your app status is in *Testing*.
   - Under Scopes, add:
     - `.../auth/documents` (Google Docs API)
     - `.../auth/gmail.compose` (Gmail API)
5. Create Credentials:
   - Click **Create Credentials** > **OAuth client ID**.
   - Select application type **Desktop App** and name it.
   - Click **Create**, then download the client JSON file.
6. Rename the downloaded JSON file to `credentials.json` and place it in the `google-mcp-server/` directory.

### 3. Generate Authorization Token

Run the utility script to perform the OAuth 2.0 consent flow locally. This generates a local token cache file:

```bash
python get_token.py
```

> [!NOTE]
> This script will automatically open your default web browser for Google Account authentication. Accept the permissions to write `token.json` to your workspace.

### 4. Run the FastAPI Server

Start the FastAPI application on your local machine:

```bash
python server.py
```

The server launches locally at `http://127.0.0.1:8000`.

---

## 🛠️ API Reference

### 1. Append to Document
Appends structured Markdown text (headers, lists, bold text) to the end of a Google Doc.

* **Endpoint**: `POST /append_to_doc`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "doc_id": "YOUR_GOOGLE_DOCUMENT_ID",
    "content": "### Section Title\nThis text contains **bolded text** and is appended automatically.\n"
  }
  ```
* **Sample Request (cURL)**:
  ```bash
  curl -X POST "http://127.0.0.1:8000/append_to_doc" \
       -H "Content-Type: application/json" \
       -d '{"doc_id": "YOUR_DOC_ID", "content": "## New Entry\nHello from Google MCP Server!\n"}'
  ```

### 2. Create Email Draft
Creates a draft email in your Gmail account.

* **Endpoint**: `POST /create_email_draft`
* **Content-Type**: `application/json`
* **Request Body**:
  ```json
  {
    "to": "recipient@example.com",
    "subject": "Greeting from MCP Gateway",
    "body": "Hello,\n\nThis draft was generated from the Google MCP Server."
  }
  ```
* **Sample Request (cURL)**:
  ```bash
  curl -X POST "http://127.0.0.1:8000/create_email_draft" \
       -H "Content-Type: application/json" \
       -d '{"to": "hello@example.com", "subject": "Test Draft", "body": "This is a test draft."}'
  ```

---

## 🔒 Security & Approval Flow

When an API request is made:
1. The server suspends request processing.
2. The endpoint details and request body payload are displayed in the server's console terminal:
   ```text
   [REQUESTED ACTION]: create_email_draft
   Payload:
   {
       "to": "recipient@example.com",
       "subject": "Greeting from MCP Gateway",
       "body": "This draft was generated from the Google MCP Server."
   }
   Approve? (y/n)
   ```
3. Enter `y` to execute the action, or `n` to reject it.
   - If rejected, the server returns a `403 Forbidden` error payload: `{"detail": "Action rejected by user"}`.

### Bypassing Approvals (Headless Mode)
Set the environment variable `DISABLE_APPROVAL_CHECK` to `true` to disable terminal approval:
```bash
# Windows (cmd)
set DISABLE_APPROVAL_CHECK=true

# Windows (PowerShell)
$env:DISABLE_APPROVAL_CHECK="true"

# Linux / macOS
export DISABLE_APPROVAL_CHECK=true
```

---

## ☁️ Cloud Deployment (e.g. Railway)

To deploy the server to a serverless platform without committing private JSON credentials, configure the following Environment Variables in your project dashboard:

| Variable | Value | Description |
| :--- | :--- | :--- |
| `GOOGLE_CREDENTIALS_JSON` | Content of `credentials.json` | The full raw JSON string from Google Cloud Console |
| `GOOGLE_TOKEN_JSON` | Content of `token.json` | The full raw authorization token JSON file |
| `DISABLE_APPROVAL_CHECK` | `true` | Required to bypass interactive terminal inputs |

### Start Command (Railway / Render)
```bash
python -m uvicorn server:app --host 0.0.0.0 --port $PORT
```
