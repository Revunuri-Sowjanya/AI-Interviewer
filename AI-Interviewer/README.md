# AI Interviewer

Resume-aware mock interview MVP built with FastAPI, SQLAlchemy, and React + Vite.

## Features

- Candidate onboarding and privacy acknowledgment
- Separate login, registration, dashboard, and public information pages with URL navigation
- Email/password accounts with secure password hashing and a private interview-history dashboard; optional Google sign-in
- Priya, a female AI interview coach with an account-free landing-page demo chat and a conversational dashboard chat
- Private PDF resume upload and text extraction
- Editable resume profile
- Groq-generated or deterministic fallback interview plans
- Text interview, per-answer evaluation, and weighted Python scoring
- Time-limited interviews (10, 15, 20, or 30 minutes), with adaptive questions until time expires
- Partial and completed reports
- Session deletion and 30-day retention configuration
- Beyond Presence Managed Agent video interviews with adaptive follow-ups and transcript-based scoring

## Run locally

### Backend

```powershell
cd backend
python -m venv .venv
.\\.venv\\Scripts\\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`. SQLite is stored at `backend/ai_interviewer.db` when running from the backend directory.

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Open `http://localhost:5173`.

If you set a frontend `.env` file, use either of these values (both are supported):
```env
VITE_API_URL=http://localhost:8000
# or
# VITE_API_URL=http://localhost:8000/api/v1
```
After changing `.env`, restart the Vite development server. The frontend normalizes either value to the `/api/v1` API base.

## Configuration

Set `GROQ_API_KEY` and `GROQ_MODEL` for live question generation, answer evaluation, and Priya's dashboard and public demo chats. The public `/api/v1/assistant/demo-chat` endpoint does not require an account and is rate-limited by client IP. Video mode uses the configured Beyond Presence avatar and requires only `BEYOND_PRESENCE_API_KEY` and `BEYOND_PRESENCE_AVATAR_ID`. The backend creates a temporary Managed Agent for each interview; Beyond Presence handles live speech recognition, conversation, and avatar speech. No LiveKit or separate TTS credentials are needed. The app retrieves the conversation transcript after the interview and evaluates answers with Groq. Provider keys remain server-side.

Beyond Presence plan limits and API permissions still apply. If managed-agent creation is not allowed for the configured account, the app reports the provider error rather than substituting a local avatar.

The app uses deterministic interview/evaluation data when provider credentials are absent or unavailable. Text interviews remain available without video-provider credentials.

### Email and Google sign-in

Email/password accounts work without third-party OAuth configuration. To enable Google sign-in, create a **Web application** OAuth client in Google Cloud, add your frontend origin (`http://localhost:5173`) as an authorized JavaScript origin, and add this authorized redirect URI:

```text
http://localhost:8000/api/v1/auth/google/callback
```

Set `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `GOOGLE_REDIRECT_URI`, and `FRONTEND_BASE_URL` in `backend/.env`, then restart the backend. Keep the client secret only in the backend environment; do not put it in frontend variables or source control. The Google button stays disabled until the backend reports that OAuth is configured. Google sign-in accepts only verified email addresses.

## Privacy

- Account passwords are stored as PBKDF2-SHA256 hashes; interview APIs require the candidate's session token.
- Resume files are stored outside the frontend public directory under `backend/uploads`.
- Random storage names replace uploaded filenames.
- Raw audio/video is not retained by this MVP.
- Candidate deletion removes interviews, answers, reports, resumes, extracted profile data, private resume files, and local provider-session records. Beyond Presence retains conversation transcripts according to its own retention policy.
- Interview deletion preserves the candidate's resume for other sessions.
- Provider limitations, inaccurate model output, and privacy notices are shown to candidates.
- Priya chat messages are sent to Groq to generate replies and are not saved to the account's interview history.
- Email verification and password recovery are not configured in this MVP.

## Tests

```powershell
cd backend
pytest
```


## Access and Priya chat

- Interview setup, resume tools, dashboard, interview sessions, and reports require a registered, authenticated account.
- Guest access is limited to the public Priya chatbot. Guests cannot create or resume interview sessions.
- Priya uses the same coaching system prompt and response service in guest and signed-in modes. Guest requests use the public, rate-limited demo endpoint and are not associated with an account.
- The application mark and favicon use the custom conversation-and-spark logo. Priya's avatar is a clearly illustrated female coach identity.
