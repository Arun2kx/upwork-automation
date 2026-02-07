# Upwork Automation — Setup & Run

This document explains how to run the provided `workflows/Upwork-Automation.json` in n8n (Docker recommended) and how to wire credentials and enhancements.

Prerequisites
- Docker & docker-compose (recommended)
- n8n account (if using n8n.cloud) or local n8n
- Apify API token
- OpenAI API key (ChatGPT-4o access)
- Airtable API key or OAuth credentials
- (Optional) SMTP or Slack webhook for alerts

Quick Docker (compose) example

1. Create a `.env` file with the variables from `credentials.example.env`.
2. Start n8n with Docker Compose (example):

```powershell
# in project root
docker run -d \
  --name n8n \
  -p 5678:5678 \
  -e N8N_BASIC_AUTH_ACTIVE=true \
  -e N8N_BASIC_AUTH_USER=admin \
  -e N8N_BASIC_AUTH_PASSWORD=changeme \
  -e GENERIC_VAULT=false \
  -v ~/.n8n:/home/node/.n8n \
  n8nio/n8n:latest
```

Import the workflow
1. Open n8n UI (`http://localhost:5678`) and log in.
2. Click Import > Paste JSON and paste the contents of `workflows/Upwork-Automation.json`.

Credentials and secure values
- The workflow file contains placeholders `REPLACE_WITH_APIFY_TOKEN`, `REPLACE_WITH_OPENAI_CRED_ID`, and `REPLACE_WITH_AIRTABLE_CRED_ID`.
- In n8n, create credentials:
  - Apify: store your token and update the HTTP Request node to use that token (replace placeholder in URL or set query param in node).
  - OpenAI: create an OpenAI credential and attach it to the `OpenAI Chat Model` node.
  - Airtable: create Airtable credential and attach to the `Create a record` node.

Testing
1. After import and credentials attached, run the `Schedule Trigger` node manually to trigger the flow.
2. Observe the `HTTP Request` node output — it should return job items. Verify `Edit Fields` produces structured items.
3. The `Analyse Job` node will call OpenAI. Check outputs for `score`, `priority`, and `reason` in structured JSON.
4. Verify records are created in Airtable.

Enhancements to implement (recommended)
1. Pre-filtering (must-do): Add an `If` node after `Edit Fields` and check `experienceLevel` or `budget` (if available). Only send items to `Analyse Job` that match your pre-filter criteria (reduces OpenAI usage & costs).
2. Alerts (must-do): Add an `If` node after `Analyse Job` that checks `output.priority == "High"`. Branch to an `Email` or `Slack` node to send an alert with job details.
3. Error handling: Add `Error Trigger` nodes or use the `Execute Workflow` node to trap and log failures. Consider storing failed items in a secondary Airtable table with error messages.

Prompt improvements
- Make the instruction shorter and include explicit examples of High/Low jobs.
- Example: include 3 short example jobs and their expected output in the prompt to the model for better consistency.

What I added to this repo
- `workflows/Upwork-Automation.json` — sanitized workflow (API tokens replaced with placeholders).
- `credentials.example.env` — template of environment variables to set for local testing.

Next steps I can do for you
- Patch the workflow JSON to add an `If` pre-filter node and an `Email/Slack` alert node (I can modify the JSON now).  
- Create a docker-compose file for n8n and example scripts to import the workflow automatically.
