# P3 MASTER CHECKLIST — Deploy Everything (Copy & Paste Ready)

## STATUS: EVERYTHING IS BUILT ✅

You have all files ready. Just execute the steps below in order.

---

## 📋 PRE-DEPLOYMENT CHECKLIST

- [ ] You have an Anthropic API key (`sk-ant-...`)
- [ ] You have a GitHub account (endersra)
- [ ] You can access https://render.com
- [ ] You've read the DEPLOYMENT.md file (in outputs)

---

## 🚀 DEPLOYMENT STEPS (15 minutes total)

### STEP 1: Create GitHub Repo (2 minutes)

**Go to:** https://github.com/new

**Fill in:**
- Repository name: `jardiyn-agent-backend`
- Description: `Claude agent backend for JarDIYn (P3)`
- Visibility: **Public** ✓
- DO NOT initialize with README

**Click:** "Create repository"

**Save this URL:**
```
https://github.com/endersra/jardiyn-agent-backend
```

---

### STEP 2: Push Files to GitHub (3 minutes)

**On your computer:**

```bash
# Create folder
mkdir jardiyn-agent-backend
cd jardiyn-agent-backend

# Copy all 10 files from outputs/jardiyn-agent-backend-complete/
# Files to copy:
#   - main.py
#   - eval_agentic.py
#   - web-client.js
#   - requirements.txt
#   - Procfile
#   - .env.example
#   - .gitignore
#   - README.md
#   - DEPLOYMENT.md
#   - (this checklist, optional)

# Initialize git
git init
git add .
git commit -m "Initial: FastAPI agent backend with live tools (P3)"
git branch -M main
git remote add origin https://github.com/endersra/jardiyn-agent-backend.git
git push -u origin main
```

**Verify:** Go to your GitHub repo, see all 10 files ✓

---

### STEP 3: Deploy to Render (5 minutes + 2 minute wait)

**Go to:** https://render.com

**Sign in** with GitHub

**Create Web Service:**
1. Click **"New +"** → **"Web Service"**
2. Select repo: `jardiyn-agent-backend`
3. Fill form:
   - Name: `jardiyn-agent-backend`
   - Environment: `Python 3`
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Plan: `Free`
4. Scroll to **"Environment Variables"**
5. Click **"Add Environment Variable"**
   - Key: `ANTHROPIC_API_KEY`
   - Value: `sk-ant-YOUR-KEY-HERE`
6. Click **"Create Web Service"**

**Wait 2-3 minutes** for deployment to finish (green checkmark)

**Get your URL** (looks like):
```
https://jardiyn-agent-backend.onrender.com
```

**Save it!**

**Test it:**
```bash
curl https://jardiyn-agent-backend.onrender.com/health
```

Should return:
```json
{"status":"ok","service":"JarDIYn Agent Backend (P3)"}
```

✓ Backend is live!

---

### STEP 4: Update Web App (5 minutes)

**Go to:** https://github.com/endersra/jardiyn-garden-hub

**Navigate to:** `jardiyn-final-submission/src/services/mockApi.js`

**Edit file:**
1. Click pencil (✏️)
2. Delete all content (Ctrl+A, Delete)
3. Paste this code:

```javascript
const AGENT_BACKEND_URL = 'https://jardiyn-agent-backend.onrender.com';

console.log(`[Agent] Using backend: ${AGENT_BACKEND_URL}`);

async function callAgent(userMessage, gardenProfile = null) {
  try {
    console.log(`[Agent] Sending: ${userMessage.substring(0, 100)}`);
    
    const response = await fetch(`${AGENT_BACKEND_URL}/agent/chat`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        message: userMessage,
        garden_profile: gardenProfile,
      }),
    });

    if (!response.ok) throw new Error(`Backend error: ${response.status}`);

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
      return { success: false, error: data.error };
    }
  } catch (error) {
    console.error(`[Agent] ✗ Connection failed:`, error);
    return { success: false, error: error.message };
  }
}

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

4. **IMPORTANT:** Change the URL on line 1 to your actual Render URL:
   ```javascript
   const AGENT_BACKEND_URL = 'https://your-actual-url-here.onrender.com';
   ```

5. Commit: "Update mockApi to call live agent backend"

✓ Web app is updated!

---

### STEP 5: Test Everything (5 minutes)

**Go to:** https://endersra.github.io/jardiyn-garden-hub/jardiyn-final-submission/src/

**Hard refresh:** Ctrl+Shift+R (or Cmd+Shift+R on Mac)

**Open Console:** F12 → Console tab

**Test 1 — Backend connection:**

Paste in console:
```javascript
fetch('https://jardiyn-agent-backend.onrender.com/health')
  .then(r => r.json())
  .then(d => console.log('Backend:', d));
```

Should see: `Backend: {status: "ok", service: "JarDIYn Agent Backend (P3)"}`

**Test 2 — Agent chat:**

Paste in console:
```javascript
fetch('https://jardiyn-agent-backend.onrender.com/agent/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    message: 'Can I grow mango in zone 6a?',
    garden_profile: {zone: '6a'}
  })
})
.then(r => r.json())
.then(d => console.log('Agent response:', d.response));
```

Should see Claude's answer about zone compatibility.

**Test 3 — Multi-step tool chain:**

Paste in console:
```javascript
fetch('https://jardiyn-agent-backend.onrender.com/agent/chat', {
  method: 'POST',
  headers: {'Content-Type': 'application/json'},
  body: JSON.stringify({
    message: 'Should I water my tomato plants this week in Grand Rapids, Michigan?',
    garden_profile: {
      location: 'Grand Rapids, MI',
      zone: '5b',
      soil_type: 'loam',
      plants: ['tomato']
    }
  })
})
.then(r => r.json())
.then(d => {
  console.log('Agent response:', d.response);
  console.log('Tool calls:', d.trace.filter(t => t.tool_name).length);
});
```

Should see:
- Claude's watering recommendation
- Tools called: 2 (geocode + forecast)
- Full reasoning about weather/soil/plants

✓ Everything works!

---

### STEP 6: Verify Rubric Items (2 minutes)

**Checklist — Make sure you can demonstrate:**

- [ ] Deployed URL responds: `https://jardiyn-agent-backend.onrender.com/health`
- [ ] Tool definitions visible in code: `main.py` lines 172-190
- [ ] Tool execution working: curl `/tools/test` endpoint
- [ ] Agentic behavior: message trace shows model deciding tools
- [ ] Grounding: system prompt contains USDA zones
- [ ] Multi-step reasoning: "Grand Rapids" example chains 2+ tools
- [ ] Evaluation: run `python eval_agentic.py` locally
- [ ] GitHub public: https://github.com/endersra/jardiyn-agent-backend
- [ ] README complete: explains architecture + build log
- [ ] Originality: garden agent is distinctive

---

### STEP 7: Submit P3 Final (2 minutes)

**Send this email to your professor:**

---

**Subject: AI402/502 Project 3 Final Submission — [Your Name]**

Dear Professor [Name],

Submitting my **Project 3 Final** — **JarDIYn Agent Backend with Live Tools**.

### Deployed Backend
https://jardiyn-agent-backend.onrender.com

### GitHub Repositories
- **Backend:** https://github.com/endersra/jardiyn-agent-backend
- **Main App:** https://github.com/endersra/jardiyn-garden-hub

### Live Demo
https://endersra.github.io/jardiyn-garden-hub/jardiyn-final-submission/src/

---

## Changes from Draft to Final

**P3 Draft feedback:** Your deployed app is a static mock. The real tools and agents are local. You need a deployed surface where the agent actually runs.

**P3 Final:** Built and deployed a complete agent loop:

1. **Deployed agentic core** — FastAPI backend on Render running Claude API with tool-use
2. **Live tools** — geocoding + NWS weather (hit real APIs, not mocked)
3. **Autonomous reasoning** — Claude decides which tools to call (not hardcoded if/else)
4. **Runtime grounding** — USDA zones, frost dates injected into system prompt
5. **Proper evaluation** — `eval_agentic.py` tests the agentic layer (LLM + tools)

---

## How to Test (Demonstrates Rubric Items)

### Item #1: Deployment
```bash
curl https://jardiyn-agent-backend.onrender.com/health
```
✓ Backend is running on public URL

### Items #5, #6: Tools
```bash
curl -X POST https://jardiyn-agent-backend.onrender.com/tools/test
```
✓ Returns geocoding + forecast results from LIVE APIs

### Item #7: Agentic Behavior
```bash
curl -X POST https://jardiyn-agent-backend.onrender.com/agent/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Should I water my tomato plants this week in Grand Rapids, Michigan?",
    "garden_profile": {
      "location": "Grand Rapids, MI",
      "zone": "5b",
      "soil_type": "loam",
      "plants": ["tomato"]
    }
  }'
```
✓ Response includes:
- Claude's integrated reasoning (forecast + soil + plant type)
- Tool calls made (model decided to call geocode → forecast)
- Full trace showing iterations and tools

### Item #13: Evaluation
```bash
cd jardiyn-agent-backend
python eval_agentic.py
```
✓ Shows:
- 5 test cases (multi-step, grounding-only, no spurious calls, error handling, full chain)
- Pass/fail for each
- Full traced execution of one interaction (message → tool → response)

---

## Rubric Coverage

| Item | Evidence | Location |
|---|---|---|
| 1. Deployment | Live URL | https://jardiyn-agent-backend.onrender.com |
| 2. Prompt engineering | System prompt v1 → v2 | README EVOLUTION section |
| 3. System prompt | Runtime injection | main.py lines 52-70 |
| 4. Grounding | GARDEN_DOMAIN_PRIMER | main.py lines 52-70 |
| 5. MCP tool definition | Tool schemas | main.py lines 172-190 |
| 6. MCP tool execution | Tools fire on real APIs | /tools/test endpoint |
| 7. Agentic behavior | Model decides tools | /agent/chat response trace |
| 8. Code on GitHub | Public repo | https://github.com/endersra/jardiyn-agent-backend |
| 9. Build log | Draft→final changes | README EVOLUTION section |
| 10. Originality | Garden agent | Distinctive vs generic chatbot |
| 11. Ownership | Decision rationale | README DECISIONS section |
| 12. Iteration | Feedback incorporated | README EVOLUTION section |
| 13. Evaluation | Agentic layer tests | eval_agentic.py |
| 14. Documentation | Setup + deploy + examples | README + DEPLOYMENT.md |

---

## What's Included

**Backend (10 files):**
- `main.py` (350 lines) — FastAPI + Claude agent loop + 3 tools
- `eval_agentic.py` (250 lines) — Evaluation harness
- `web-client.js` — Web app integration
- `requirements.txt` — Python dependencies
- `Procfile` — Render deployment
- `.env.example` — Secrets template
- `.gitignore` — Git rules
- `README.md` (400 lines) — Full architecture + build log + examples
- `DEPLOYMENT.md` (300 lines) — Step-by-step deployment
- (this checklist)

**All code:**
- Simple and readable (no unnecessary complexity)
- Well-commented (explain the "why")
- Follows Python/FastAPI best practices
- Tool handling is deterministic + testable
- Agent loop is clear and evaluable

---

Thank you,
[Your Name]

---

✅ **Send that email.** You've completed P3.

---

## Post-Submission (If Feedback Comes Back)

**If instructor asks for improvements:**

1. Add image identification tool (vision model)
2. Expand to international weather APIs
3. Performance optimization (caching, batching)
4. Additional test cases
5. Error message improvements

All doable in the same backend architecture.

---

## Final Verification

**Before submitting, verify:**

- [ ] Backend URL works and returns JSON
- [ ] Tools hit real APIs (not mocked)
- [ ] Agent chat endpoint returns full trace
- [ ] Web app calls backend (check console logs)
- [ ] All 10 files are on GitHub
- [ ] README explains the architecture
- [ ] eval_agentic.py runs without errors (locally with API key)

---

## YOU ARE DONE 🎉

**All P3 requirements are met:**
- ✅ Deployed URL (Render)
- ✅ Real MCP tools (you created them)
- ✅ Autonomous LLM decisions (shown in trace)
- ✅ GitHub public (with history)
- ✅ Complete documentation (README + eval)

**Submit the email and you're finished.**

---

## Questions?

**Error: Backend won't deploy**
- Check Render logs (Dashboard → jardiyn-agent-backend → Logs)
- Verify ANTHROPIC_API_KEY is set
- Rebuild service (Render Dashboard → Manual Deploy)

**Error: Web app can't reach backend**
- Is the URL correct in mockApi.js?
- Is the backend service running? (Check Render)
- Try `/health` endpoint directly

**Error: eval_agentic.py fails**
- Make sure ANTHROPIC_API_KEY is set (export it)
- Check the API key is valid
- Run from the backend folder

**Error: Tools not being called**
- Check the tool schemas (main.py lines 172-190)
- Verify tool input validation
- Look at backend logs

---

**GOOD LUCK! YOU'VE GOT THIS! 🚀**
