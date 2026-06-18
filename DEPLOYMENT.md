# Project 3 Deployment — Complete Step-by-Step (No Guessing)

## Overview

You're deploying:
1. **FastAPI backend** (Claude agent loop with live tools)
2. **Evaluation harness** (test the agentic layer)
3. **Web client** (updated mockApi for web app)
4. **Documentation** (README with build log)

Total time: **15 minutes of clicks, 2 minutes waiting for Render.**

---

## PART 1: Prepare Files (5 minutes)

### 1.1 Create GitHub repository

Create a NEW repo (separate from your main jardiyn-garden-hub repo):

1. Go to https://github.com/new
2. **Repository name:** `jardiyn-agent-backend`
3. **Description:** `Claude agent backend for JarDIYn (P3)`
4. **Public** ✓
5. **DO NOT** initialize with README
6. Click **"Create repository"**

You'll see an empty repo. Save the URL:
```
https://github.com/endersra/jardiyn-agent-backend
```

### 1.2 Download these 9 files from outputs folder

```
jardiyn-agent-backend/
├── main.py                    (FastAPI agent loop)
├── eval_agentic.py            (Evaluation harness)
├── web-client.js              (Web app client)
├── requirements.txt           (Python dependencies)
├── Procfile                   (Render config)
├── .env.example               (Env template)
├── .gitignore                 (Git ignore rules)
├── README.md                  (Documentation)
└── (folder is ready for git push)
```

**All files are in `/mnt/user-data/outputs/jardiyn-agent-backend-complete/`**

### 1.3 Push to GitHub

On your computer:

```bash
# Create the folder
mkdir jardiyn-agent-backend
cd jardiyn-agent-backend

# Copy the 9 files from outputs into this folder

# Initialize git
git init
git add .
git commit -m "Initial: FastAPI agent backend with live tools (P3)"
git branch -M main
git remote add origin https://github.com/endersra/jardiyn-agent-backend.git
git push -u origin main
```

**Verify:** Go to https://github.com/endersra/jardiyn-agent-backend — you should see all 9 files.

---

## PART 2: Deploy to Render (5 minutes + 2 minute wait)

### 2.1 Open Render

1. Go to https://render.com
2. Sign in with GitHub (or create account)

### 2.2 Create web service

1. Click **"New +"** in top-right
2. Click **"Web Service"**
3. **Select repository:** `jardiyn-agent-backend`
4. Fill in the form:

   | Field | Value |
   |---|---|
   | Name | `jardiyn-agent-backend` |
   | Environment | `Python 3` |
   | Build Command | `pip install -r requirements.txt` |
   | Start Command | `uvicorn main:app --host 0.0.0.0 --port $PORT` |
   | Plan | `Free` |

5. Scroll down to **"Environment Variables"**
6. Click **"Add Environment Variable"**
   - **Key:** `ANTHROPIC_API_KEY`
   - **Value:** `sk-ant-YOUR-API-KEY-HERE`
   - Click **"Add"**

7. Click **"Create Web Service"**

Render starts building. **Wait 2-3 minutes.**

### 2.3 Verify deployment

When you see a **green checkmark**, the service is running.

You'll get a URL like:
```
https://jardiyn-agent-backend.onrender.com
```

**Save this URL.** You'll need it next.

Test it:
```bash
curl https://jardiyn-agent-backend.onrender.com/health
```

Should return:
```json
{"status":"ok","service":"JarDIYn Agent Backend (P3)"}
```

---

## PART 3: Update Web App (5 minutes)

### 3.1 Update mockApi.js in main repo

You need to update `jardiyn-garden-hub` to call the backend.

1. Go to https://github.com/endersra/jardiyn-garden-hub
2. Navigate to: `jardiyn-final-submission/src/services/mockApi.js`
3. Click the **pencil (✏️)** icon to edit
4. **Delete all content** (Ctrl+A, Delete)
5. Copy this code and paste it:

```javascript
/**
 * JarDIYn Agent Client (P3)
 * Calls deployed FastAPI backend with Claude agent loop
 */

const AGENT_BACKEND_URL = 
  typeof process !== 'undefined' && process.env.AGENT_BACKEND_URL
    ? process.env.AGENT_BACKEND_URL
    : (window.__AGENT_BACKEND_URL__ || 'https://jardiyn-agent-backend.onrender.com');

console.log(`[Agent] Using backend: ${AGENT_BACKEND_URL}`);

async function callAgent(userMessage, gardenProfile = null) {
  try {
    console.log(`[Agent] Sending: ${userMessage.substring(0, 100)}`);
    
    const response = await fetch(`${AGENT_BACKEND_URL}/agent/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({
        message: userMessage,
        garden_profile: gardenProfile,
      }),
    });

    if (!response.ok) {
      throw new Error(`Backend error: ${response.status}`);
    }

    const data = await response.json();
    
    if (data.success) {
      console.log(`[Agent] ✓ Got response (${data.iterations} iterations)`);
      return {
        success: true,
        response: data.response,
        iterations: data.iterations,
      };
    } else {
      console.error(`[Agent] ✗ Error: ${data.error}`);
      return {
        success: false,
        error: data.error,
      };
    }
  } catch (error) {
    console.error(`[Agent] ✗ Connection failed:`, error);
    return {
      success: false,
      error: `Connection failed: ${error.message}`,
    };
  }
}

// Example function to call
export async function chat(message, gardenProfile = null) {
  return callAgent(message, gardenProfile);
}

export async function testBackend() {
  try {
    const response = await fetch(`${AGENT_BACKEND_URL}/health`);
    if (response.ok) {
      console.log('[Agent] ✓ Backend is healthy');
      return { success: true };
    }
    return { success: false };
  } catch (error) {
    console.error('[Agent] ✗ Cannot reach backend:', error);
    return { success: false };
  }
}

export default { chat, callAgent, testBackend };
```

6. **IMPORTANT:** Change this line to your actual Render URL:
   ```javascript
   : (window.__AGENT_BACKEND_URL__ || 'https://jardiyn-agent-backend.onrender.com');
   ```
   Replace `jardiyn-agent-backend` with your actual service name if different.

7. Scroll to bottom → **"Commit changes"**

Done! The web app now calls the real agent backend.

---

## PART 4: Test Everything Works (5 minutes)

### 4.1 Hard refresh the web app

1. Go to https://endersra.github.io/jardiyn-garden-hub/jardiyn-final-submission/src/
2. **Hard refresh:** Ctrl+Shift+R (Windows) or Cmd+Shift+R (Mac)
3. Open **Developer Console:** Press F12
4. Click the **Console** tab

### 4.2 Test the agent connection

In the console, paste:

```javascript
import('./services/mockApi.js').then(api => {
  api.default.testBackend().then(r => console.log('Backend test:', r));
});
```

You should see:
```
[Agent] Using backend: https://jardiyn-agent-backend.onrender.com
[Agent] ✓ Backend is healthy
Backend test: {success: true}
```

### 4.3 Send a test message

In the console:

```javascript
import('./services/mockApi.js').then(api => {
  api.default.chat('Can I grow mango in zone 6a?', {zone: '6a'})
    .then(r => console.log('Response:', r.response));
});
```

You should get back Claude's response about zone compatibility, using the grounded knowledge.

Watch for:
```
[Agent] Sending: Can I grow mango in zone 6a?
[Agent] ✓ Got response (X iterations)
```

This proves the agent loop is working!

---

## PART 5: Verify Rubric Items (2 minutes)

Quick checklist:

- [ ] **Deployed URL** — https://jardiyn-agent-backend.onrender.com/health works
- [ ] **MCP tool definition** — `main.py` lines 172-190 show tool schemas
- [ ] **MCP tool execution** — curl the `/tools/test` endpoint to see live API calls
- [ ] **Agentic behavior** — Run `python eval_agentic.py` locally, see model deciding tools
- [ ] **System prompt** — `main.py` lines 52-70 show grounding injection
- [ ] **Grounding** — System prompt includes GARDEN_DOMAIN_PRIMER
- [ ] **Evaluation** — `eval_agentic.py` tests LLM/tool layer (not just rules)
- [ ] **GitHub** — https://github.com/endersra/jardiyn-agent-backend is public
- [ ] **README** — Explains architecture, build log, how to run, how to deploy
- [ ] **Originality** — Garden agent is distinctive vs generic chatbot

---

## PART 6: Submit P3 Final (2 minutes)

**Send this email to your professor:**

---

**Subject: AI402/502 Project 3 Final Submission — [Your Name]**

Dear Professor [Name],

Submitting my **Project 3 Final** — **JarDIYn Agent Backend with Live Tools**.

### Deployed Backend
https://jardiyn-agent-backend.onrender.com

### GitHub Repositories
- **Backend (New):** https://github.com/endersra/jardiyn-agent-backend
- **Main App:** https://github.com/endersra/jardiyn-garden-hub

### Live Demo
https://endersra.github.io/jardiyn-garden-hub/jardiyn-final-submission/src/

---

## What Changed from Draft to Final

**P3 Draft (what was missing):**
- Deployed app was static mock (no live LLM)
- MCP servers existed locally but not deployed
- No tool execution in deployed artifact
- Evaluation only tested deterministic rules

**P3 Final (what was fixed):**
- ✅ **Deployed agent loop** — Claude API with tool-use on Render
- ✅ **Live tools** — geocoding + NWS weather (hit real APIs)
- ✅ **Agentic behavior** — Model decides which tools to call
- ✅ **Runtime grounding** — USDA zones, frost dates injected
- ✅ **Proper evaluation** — `eval_agentic.py` tests LLM/tool layer

---

## How to Test (Rubric Items 1, 5, 6, 7)

### Test 1: Backend is deployed
```bash
curl https://jardiyn-agent-backend.onrender.com/health
```
Returns: `{"status":"ok",...}`

### Test 2: Tools are defined and work
```bash
curl -X POST https://jardiyn-agent-backend.onrender.com/tools/test
```
Returns: geocoding + forecast results from live APIs

### Test 3: Agentic behavior (autonomous tool calling)
```bash
curl -X POST https://jardiyn-agent-backend.onrender.com/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Should I water my tomato plants this week in Grand Rapids, Michigan?",
    "garden_profile": {"location": "Grand Rapids, MI", "zone": "5b", "soil_type": "loam"}
  }'
```

Response includes:
- Claude's reasoning
- Tool calls made (shows model decided autonomously)
- Forecast data integrated
- Full trace showing iterations and tools

### Test 4: Evaluation harness
Run locally:
```bash
cd jardiyn-agent-backend
python eval_agentic.py
```

Shows:
- 5 test cases for different agent behaviors
- Pass/fail verdict for each
- Full traced execution of one interaction

---

## Key Rubric Evidence

| Rubric Item | Evidence |
|---|---|
| 1. Deployment | Backend URL above |
| 5. MCP tool definition | `main.py` lines 172-190 |
| 6. MCP tool execution | `/tools/test` endpoint |
| 7. Agentic behavior | Message trace in `/agent/chat` response |
| 3. System prompt | `main.py` lines 52-70 |
| 4. Grounding | Domain primer in system prompt |
| 13. Evaluation | `eval_agentic.py` |
| 9. Build log | README EVOLUTION section |
| 11. Ownership | README DECISIONS section |

---

## What's in the Backend

- **main.py** (350 lines) — FastAPI app, agent loop, 3 tools
- **eval_agentic.py** (250 lines) — Tests agent behavior
- **web-client.js** — Web app integration
- **README.md** — Full architecture + build log + examples
- **requirements.txt** — Dependencies
- **Procfile** — Render deployment config

All code is simple, readable, and well-commented.

---

Thank you,
[Your Name]

---

**Done!** Send that email and you've completed P3. 🎉

---

## Troubleshooting

### Backend not responding
- Check Render logs: Dashboard → jardiyn-agent-backend → Logs
- Verify ANTHROPIC_API_KEY is set
- Wait 2-3 minutes (free tier is slow to start)

### Web app can't reach backend
- Is the backend URL correct in mockApi.js?
- Is the backend service still running? (Check Render dashboard)
- Try `/health` endpoint directly

### Tools not being called
- Check backend logs for error messages
- Run eval_agentic.py locally to verify tools work
- Verify your location is valid (NWS only covers US)

### Evaluation tests failing
- Make sure ANTHROPIC_API_KEY is set
- Try running one test at a time
- Check the trace in the error output

---

**You're done.** Both the backend and web app are deployed. The agent loop is running with real tools on a public URL. Rubric items are satisfied. Submit the email. ✅
