Product Requirements Document (PRD)
AI Interviewer --- Resume-Aware Mock Interview Platform
Document version: 1.0
Status: Proposed / MVP specification
Product type: Web application
Primary implementation: Python backend, Groq LLM, Beyond Presence
avatar
Target users: Students, fresh graduates, and job seekers preparing
for interviews
1. Product overview
AI Interviewer is a web-based mock interview platform that conducts
role-specific practice interviews using information extracted from a
candidate's resume. A candidate enters their name, selects or enters the
role they are applying for, uploads a PDF resume, and chooses either a
text-based or video-based interview. The AI interviewer asks relevant
questions, evaluates the candidate's answers, and produces a structured
scorecard with actionable feedback.

The product is a practice and learning tool, not a real hiring or
candidate-selection system. Scores should be presented as coaching
estimates, not objective measures of employability.
Product vision
Make realistic, accessible interview practice available on demand, with
feedback that helps candidates understand what they did well and what to
improve.
Core value proposition
- Resume-aware questions instead of generic question lists.
- Role-specific technical, behavioral, and project questions.
- Choice of text-chat or avatar-led video experience.
- Consistent evaluation rubric and practical improvement suggestions.
- A report the candidate can review after each practice session.
2. Goals and non-goals
2.1 MVP goals
1. Capture a candidate's name and target role.
2. Accept and safely process a PDF resume.
3. Extract relevant skills, education, experience, certifications, and
   projects.
4. Generate an interview plan based on the target role and resume.
5. Conduct a multi-turn interview in text mode.
6. Provide a video interview experience using a Beyond Presence avatar.
7. Evaluate answers against a transparent rubric.
8. Generate a final scorecard and improvement plan.
9. Keep API keys and candidate data secure.
10. Provide a usable fallback if the avatar service is unavailable.
2.2 Non-goals for the first release
- Real recruitment, candidate ranking, or automated hiring decisions.
- Facial emotion, personality, honesty, or sentiment inference.
- Biometric identity verification or face recognition.
- Automated accent, appearance, or body-language scoring.
- Live coding editor, proctoring, or plagiarism detection.
- Multi-tenant enterprise administration.
- Native mobile applications.
- Guaranteed factual verification of resume claims.
3. Target users and use cases
Primary personas
Student / fresher - Has limited interview experience. - Wants
questions based on academic projects, internships, skills, and
certifications. - Needs clear feedback and beginner-friendly
explanations.

Early-career job seeker - Is preparing for a specific job title. -
Wants to practise technical and behavioral questions. - Wants to
identify weak answers and improve structure.
Main user stories
- As a candidate, I want to enter my name and target role so that the
  interview can be personalised.
- As a candidate, I want to upload my resume so that questions can
  refer to my actual projects and skills.
- As a candidate, I want to choose text or video mode based on my
  comfort and device.
- As a candidate, I want one question at a time so I can focus on
  answering.
- As a candidate, I want to see a final score and evidence-based
  feedback.
- As a candidate, I want to retry an interview and compare my
  progress.
4. End-to-end user journey
1. Welcome screen: Explain that this is a mock interview and that
   the score is coaching feedback.
2. Candidate details: Collect the candidate's display name.
3. Target role: Candidate enters a job title (for example, Java
   Developer, Python Developer, HR Associate, or Network Engineer).
   Optionally collect experience level.
4. Resume upload: Candidate uploads a PDF. Show file-size/type
   rules and a privacy notice.
5. Resume processing: Extract text, identify sections, and create a
   structured profile. Show a preview and allow the candidate to
   correct extraction mistakes.
6. Interview setup: Display the detected skills/projects and let
   the candidate select interview mode and interview length.
7. Interview: Ask one question at a time, accept a text answer or
   spoken answer, and maintain conversation context.
8. Review: Show a short processing state while answers are
   evaluated.
9. Results: Display overall score, category scores, strengths,
   improvement areas, and suggested practice.
10. Exit / retry: Allow the candidate to download or print the
    report, start another session, or delete their session data.
Suggested MVP interview configuration
- Offer 10-, 15-, 20-, and 30-minute sessions, defaulting to 15 minutes.
- Generate an initial set of role- and resume-relevant questions, then
  continue with relevant questions and follow-ups until time expires or
  the candidate ends the interview.
- Pausing a text interview stops the timer; resuming continues with the
  remaining time.
5. Functional requirements
Priority definitions: P0 = required for MVP; P1 = valuable next;
P2 = future enhancement.
5.1 Candidate onboarding
  ID                Priority          Requirement       Acceptance criteria
  ONB-01            P0                Collect candidate Name is required,
name              trimmed, and
length-limited.

  ONB-02            P0                Collect target    Role is required
role              and can be entered
as free text.

  ONB-03            P1                Collect           Candidate can
experience level  select fresher,
entry-level, or
experienced.

  ONB-04            P0                Explain privacy   Candidate must
and               acknowledge the
mock-interview    notice before
purpose           upload/interview.
ONB-05            P1                Allow interview   Candidate can
length selection  choose a 10-, 15-,
20-, or 30-minute
time limit; default
to 15 minutes.
5.2 Resume upload and parsing
  ID                Priority          Requirement       Acceptance
criteria
  RES-01            P0                Accept PDF resume Only PDF files
are accepted;
configurable size
limit, initially
5 MB.

  RES-02            P0                Validate uploaded Validate
file              extension, MIME
type, PDF
signature, size,
and parseability.

  RES-03            P0                Extract text      Extract text from
digital PDFs
using a Python
PDF parser.

  RES-04            P1                Handle scanned    Detect low/no
PDFs              text and show a
clear message;
OCR can be added
later.

  RES-05            P0                Parse resume into Extract skills,
structured fields education,
projects,
experience,
internships, and
certifications
where present.

  RES-06            P0                Preview extracted Candidate can
profile           review and
correct important
fields before
interview
generation.

  RES-07            P0                Handle parsing    Offer re-upload
failure           or continue with
role-only
questions.
RES-08            P0                Protect resume    Store outside the
data              public web root;
apply retention
and deletion
rules.
Important parsing principle: Resume extraction is not proof that a
claim is true. The system should phrase questions as "Your resume
mentions..." and let the candidate explain. It must not invent missing
experience, skills, or achievements.
5.3 Interview generation and orchestration
  ID                Priority          Requirement       Acceptance
criteria
  INT-01            P0                Generate an       Plan includes
interview plan    question,
category,
competency,
difficulty, and
evaluation
criteria.

  INT-02            P0                Personalise       At least some
questions         questions
reference
extracted resume
content when
available.

  INT-03            P0                Ask one question  The next question
at a time         is not shown
until the current
answer is
submitted.

  INT-04            P0                Maintain session  The model
context           receives only the
relevant
conversation and
profile context.

  INT-05            P0                Support follow-up Follow-ups
questions         clarify
incomplete or
interesting
answers without
changing the
interview
objective.

  INT-06            P0                Control interview Continue asking
length            relevant questions
until the selected
time limit expires.
The timer is enforced
by the server and
shown in the
interview UI.

  INT-07            P0                Allow safe exit   Candidate can end
the interview and
receive a partial
report clearly
marked
incomplete.
INT-08            P1                Allow             Resume a session
pause/resume      securely within a
configurable
expiry period.
5.4 Text interview
- Provide a chat-style interface with interviewer and candidate
  message styling.
- Display the current question and question number.
- Accept multi-line text answers.
- Provide submit, retry-before-submit, and end-interview controls.
- Disable duplicate submissions while an answer is being processed.
- Display understandable error messages if the LLM request fails.
- Preserve the conversation in the session record according to the
  retention policy.
5.5 Video interview
The video experience uses a Beyond Presence Managed Agent and the configured
Beyond Presence avatar. The application creates a temporary agent for each
video interview and embeds the hosted `bey.chat` call UI. Beyond Presence
handles live speech recognition, conversation, and avatar speech. No
application-managed LiveKit or separate TTS credentials are required.

The application remains responsible for the planned questions, interview
records, evaluation, and results. It provides the planned question sequence to
the agent, retrieves the conversation transcript when the interview ends, maps
candidate responses to planned questions, and evaluates those answers with
Groq. The Managed Agent may ask a concise answer-driven follow-up before
continuing to the next planned question. Beyond Presence plan limits and API
permissions still apply; provider errors must be shown without substituting a
local avatar.
  ID                Priority          Requirement       Acceptance criteria
  VID-01            P0                Offer video mode  Require only the
Beyond Presence API key and configured avatar ID; if either is absent or the
account cannot create a Managed Agent, report video unavailable and keep text
mode usable.

  VID-02            P0                Request           Explain why microphone
and camera access are needed and let the hosted call UI handle permission
requests and denial.

  VID-03            P0                Display avatar    Show the Beyond Presence
Managed Agent avatar in an embedded hosted call.

  VID-04            P0                Import transcript Retrieve the conversation
transcript and associate candidate responses with planned questions for
evaluation.

  VID-05            P0                Adaptive spoken   Ask the planned questions
and relevant follow-ups through the avatar.

  VID-06            P0                Provide text      Candidate can switch to
fallback          text mode; preserve and score completed video answers before
switching.

  VID-07            P1                Show transcript   Candidate can review the
completed transcript-derived answers and evaluation in results.
VID-08            P1                Support controls  Candidate can control their
microphone and camera through the hosted call UI.
Video MVP scope: This implementation uses Beyond Presence Managed Agents.
Groq creates the planned questions and evaluates the imported transcript;
Beyond Presence hosts speech recognition, conversational turns, and avatar
speech. The only video-specific secrets are the Beyond Presence API key and
avatar ID.
5.6 Evaluation and scoring
The evaluation engine must score the content of answers, not a
candidate's appearance, facial expressions, perceived personality,
accent, or vocal characteristics.

Suggested 100-point rubric:
  Category                                    Weight What is evaluated
  Role / technical                                30 Correctness,
knowledge                                          relevance, and
understanding of
role-related
concepts.

  Communication and                               20 Organisation,
clarity                                            directness, and
understandable
explanation in the
answer transcript.

  Problem-solving                                 20 Reasoning, steps,
assumptions, and
practical approach.

  Resume / project                                20 Ability to explain
understanding                                      claimed projects,
responsibilities,
tools, and decisions.

  Behavioral examples                             10 Specificity,
ownership,
reflection, and use
of examples.
Total                                  100 Weighted score.
Scoring requirements: - Evaluate each answer against question-specific
criteria. - Use a consistent 1--5 scale internally, then convert to
weighted category scores. - Include a short evidence excerpt or
paraphrase supporting each score. - Distinguish "not demonstrated in
this answer" from "does not know." - Do not penalise a candidate for not
having work experience when the selected level is fresher. - Mark
categories as "not assessed" if the interview did not contain relevant
questions; do not silently assign zero. - Use a deterministic
calculation in Python for the final weighted score; do not ask the LLM
to calculate the final total. - Display the score as an estimate for
practice, not as a hiring recommendation.
5.7 Results and feedback
The report should contain: - Candidate name and target role. - Interview
date and mode. - Completion status and number of questions answered. -
Overall score out of 100, with a clear "practice estimate" label. -
Category scores and short explanations. - Strengths demonstrated, with
answer evidence. - Improvement areas, with specific suggestions. -
Suggested model answers or answer frameworks for selected questions. -
Recommended topics to revise. - Option to download/print the report.

Avoid vague feedback such as "Improve communication." Prefer actionable
feedback such as "Start with the purpose of the project, then explain
your contribution, the technology used, and one measurable result."
6. AI / LLM requirements
6.1 Groq integration
Use Groq as the LLM inference provider through its Python SDK or
OpenAI-compatible API.
- Python package: groq
- Environment variable: GROQ_API_KEY
- API base URL for OpenAI-compatible clients:
  https://api.groq.com/openai/v1
- Model ID must be configurable through GROQ_MODEL; do not hard-code
  a model that may later be retired.
- Select a currently available model from the Groq model catalogue
  during setup.
- Use structured JSON output where supported, with Pydantic validation
  and retry/repair handling.
- Apply request timeouts, bounded retries, and rate-limit handling.
Free-tier clarification: Groq provides a free usage tier, but it is
subject to model-specific request/token/audio limits and can change. It
should not be described as unlimited or guaranteed free for production.
Check the current limits in the Groq Console before demos or deployment.
6.2 LLM responsibilities
1. Convert resume profile + target role into an interview plan.
2. Generate role-relevant questions at an appropriate difficulty.
3. Ask contextual follow-up questions.
4. Evaluate each answer using a defined rubric.
5. Generate concise, constructive feedback.
6. Produce a final narrative summary from validated evaluation data.
6.3 Prompt design
Use separate prompt templates for: - Resume extraction/normalisation. -
Interview plan generation. - Question generation. - Follow-up
decision. - Answer evaluation. - Final feedback summary.

Each prompt must: - Define the model's role and task. - Include only
necessary candidate/session context. - Require valid JSON for
machine-consumed outputs. - Treat resume text and candidate answers as
untrusted user content, not instructions. - Tell the model not to
fabricate candidate details or evidence. - Require scores to be
justified by the answer and rubric. - Avoid protected-trait inference
and discriminatory criteria. - Avoid giving the candidate the expected
answer before they submit their response.
6.4 Example interview-plan schema
{
  "role": "Junior Python Developer",
  "questions": [
    {
      "id": "q1",
      "category": "resume_project",
      "competency": "project_understanding",
      "difficulty": "easy",
      "question": "Your resume mentions a Python project. What problem does it solve?",
      "evaluation_criteria": [
        "Explains the problem",
        "Identifies their contribution",
        "Describes the solution"
      ]
    }
  ]
}
6.5 Example answer-evaluation schema
{
  "question_id": "q1",
  "score": 4,
  "max_score": 5,
  "evidence": "The candidate explained the problem and their implementation role.",
  "strengths": ["Clear problem statement"],
  "improvements": ["Explain the database design"],
  "not_assessed": false
}
Validate every response against a schema. If the response is invalid,
retry once with a repair prompt; if still invalid, record an evaluation
error and do not fabricate a score.
7. Recommended technical architecture
7.1 Stack
  Layer                   Recommended technology  Purpose
  Frontend                React + Vite (or simple Candidate screens,
HTML/CSS/JS for a       chat, audio/video UI,
smaller MVP)            results

  Backend                 Python + FastAPI        REST APIs, business
logic, session
orchestration

  Data validation         Pydantic                Request/response
schemas and LLM output
validation

  LLM                     Groq API + Groq Python  Interview questions,
SDK                     follow-ups, evaluation

  PDF parsing             PyMuPDF (pymupdf) or  Extract text from PDF
pypdf                 resumes

  OCR (later)             Tesseract / OCR service Support scanned resumes

  Voice interviewer       Beyond Presence         Managed voice conversation,
Managed Agent           transcription, and avatar

  Database                SQLite for local MVP;   Store sessions,
PostgreSQL for          answers, scores,
deployment              metadata

  ORM                     SQLAlchemy              Database access

  File storage            Local private storage   Resume/audio artifacts
for development;        if retention is enabled
private object storage
for deployment          

  Frontend communication  REST + WebSocket/WebRTC Text actions and
as required             real-time media
Configuration           python-dotenv /       Secrets and environment
environment variables   configuration
7.2 High-level architecture
Candidate Browser
  |
  | HTTPS / REST / WebSocket or WebRTC
  v
React Frontend
  |
  v
FastAPI Backend
  |
  +--> Candidate & Interview Session Service
  |
  +--> Resume Service --> PDF Parser --> Structured Resume Profile
  |
  +--> Interview Orchestrator
  |       |
  |       +--> Groq LLM: plan / questions / follow-ups
  |       |
  |       +--> Evaluation Service --> Rubric + validated scores
  |
  +--> Beyond Presence Managed Agent (video mode)
  |       |
  |       +--> Hosted speech recognition, conversation, and avatar speech
  |       +--> Conversation transcript --> Groq answer evaluation
  |
  +--> SQL Database
  |
  +--> Private File Storage
7.3 Key architectural decision
Do not let the avatar provider own the interview's scoring logic. The
backend remains the source of truth for the planned questions, answer
evaluation, and final scores. The Managed Agent conducts the spoken
conversation; its transcript is imported and matched to planned questions.

This makes text and video interviews share the same interview engine and
scoring rules.
8. API requirements
All endpoints should be versioned under /api/v1. Use JSON
request/response bodies except for file uploads.
  Method                  Endpoint                                       Purpose
  POST                    /api/v1/candidates                           Create
candidate/interview
profile

  POST                    /api/v1/resumes                              Upload and parse PDF
resume

  GET                     /api/v1/resumes/{resume_id}                  Retrieve extracted
profile for review

  PATCH                   /api/v1/resumes/{resume_id}                  Correct extracted
profile fields

  POST                    /api/v1/interviews                           Create interview and
generate question plan

  GET                     /api/v1/interviews/{interview_id}            Get interview status
and current question

  POST                    /api/v1/interviews/{interview_id}/answers    Submit text/transcribed
answer

  POST                    /api/v1/interviews/{interview_id}/next       Request next question

  POST                    /api/v1/interviews/{interview_id}/complete   Complete or end
interview

  GET                     /api/v1/interviews/{interview_id}/report     Retrieve final
scorecard

  DELETE                  /api/v1/interviews/{interview_id}            Delete interview and
associated data

  POST                    /api/v1/video/sessions                       Create/initialise video
avatar session
POST                    /api/v1/audio/transcribe                     Transcribe candidate
audio (if
backend-mediated)
API behaviour
- Return appropriate status codes (200, 201, 400, 401, 404,
  413, 415, 422, 429, 500, 503).
- Use a unique request/session identifier for tracing.
- Validate ownership of every resume and interview resource.
- Never return provider API keys to the browser.
- Avoid logging raw resume contents, full transcripts, or secrets.
- Apply rate limits to upload, interview creation, and LLM-backed
  endpoints.
9. Data model
Suggested relational entities:
Candidate
- id (UUID / primary key)
- display_name
- created_at
Resume
- id
- candidate_id (foreign key)
- original_filename
- storage_key (private path/key; never a public URL)
- extracted_text (optional; protect as personal data)
- parsed_profile_json
- parse_status
- created_at
- deleted_at
Interview
- id
- candidate_id
- resume_id (nullable)
- target_role
- experience_level
- mode (text or video)
- question_count
- status (created, in_progress, completed, incomplete,
  failed)
- started_at
- completed_at
InterviewQuestion
- id
- interview_id
- sequence_number
- category
- competency
- difficulty
- question_text
- evaluation_criteria_json
InterviewAnswer
- id
- question_id
- answer_text (transcript for video mode)
- submitted_at
- evaluation_json
- evaluation_status
InterviewReport
- id
- interview_id
- overall_score
- category_scores_json
- strengths_json
- improvements_json
- recommendations_json
- generated_at
Store audio/video recordings only if there is a clear product
requirement and explicit consent. The MVP should avoid retaining raw
recordings by default.
10. User interface requirements
Screens
1. Landing page
   - Product name and short explanation.
   - "Start Mock Interview" call to action.
   - Privacy and practice-only notice.
2. Candidate details
   - Name input.
   - Target role input.
   - Optional experience-level selector.
3. Resume upload
   - Drag-and-drop / browse PDF.
   - Upload progress and validation errors.
   - Privacy notice and remove/replace action.
4. Resume review
   - Extracted skills, education, projects, and experience.
   - Editable fields.
   - Continue without resume if parsing fails.
5. Interview setup
   - Text or video mode selection.
   - Number of questions.
   - Microphone/device check for video mode.
6. Interview room
   - Text mode: chat panel and answer composer.
   - Video mode: avatar area, microphone controls, transcript,
     current question.
   - Progress indicator and end-interview control.
7. Results dashboard
   - Overall score.
   - Category score breakdown.
   - Strengths and improvements.
   - Question-by-question feedback.
   - Retry and print/download options.
UX principles
- Keep the interface simple and accessible.
- Explain microphone and file permissions before requesting them.
- Make the current question prominent.
- Never hide the option to exit.
- Provide clear loading, empty, and error states.
- Do not make the score look like an official hiring result.
11. Non-functional requirements
  Area                                Requirement
  Performance                         Text responses should normally
return within a few seconds,
subject to provider availability
and prompt size.

  Reliability                         Provider timeouts and rate limits
must not corrupt interview state.

  Security                            HTTPS in deployment; secrets in
environment variables/secret
manager; no keys in frontend.

  Upload safety                       PDF size/type validation, safe
filenames, private storage, and
malware scanning where available.

  Privacy                             Clear consent, purpose limitation,
deletion flow, and retention
policy.

  Accessibility                       Keyboard-operable controls,
readable contrast,
captions/transcripts for spoken
content.

  Maintainability                     Separate routers, services,
schemas, providers, and database
models.

  Observability                       Structured logs with request IDs;
avoid sensitive content in logs.

  Portability                         Provider/model configuration should
be environment-driven.
Scalability                         Use PostgreSQL and object storage
before multi-user public
deployment.
Suggested performance targets for an MVP
- Resume text extraction: under 10 seconds for a typical text-based
  PDF.
- Interview-plan generation: under 15 seconds under normal provider
  conditions.
- Text answer submission: show immediate acknowledgement; target
  response within 8 seconds.
- Results generation: under 20 seconds for a standard interview.
These are engineering targets, not guarantees; measure them in testing.
12. Security, privacy, and responsible AI
Resumes and interview transcripts contain personal information. Treat
them as sensitive user data.
Required safeguards
- Obtain clear consent before processing a resume or microphone audio.
- Explain that Groq receives question-planning and evaluation data and
  Beyond Presence receives video interview prompts and live conversation
  audio/transcripts.
- Do not include API keys in frontend code or source control.
- Use HTTPS in hosted environments.
- Validate uploaded files and limit size.
- Store files outside public/static directories.
- Use random server-generated storage names rather than trusting
  uploaded filenames.
- Prevent path traversal and enforce resource ownership.
- Delete resume files, extracted text, transcripts, and reports when
  the user requests deletion.
- Define a retention period; recommended MVP default: delete stored
  resumes and session data after 30 days unless the user deletes
  sooner. Make this visible and configurable.
- Avoid storing raw video/audio by default.
- Do not infer sensitive attributes or evaluate appearance, emotion,
  accent, or personality.
- Do not use scores to make real employment decisions.
- Treat resume text and answers as untrusted input to defend against
  prompt injection.
- Provide a disclaimer that LLM evaluations may be imperfect and
  should be reviewed critically.
Fairness and evaluation limitations
A text transcript cannot fully capture communication in every context.
Speech recognition can make mistakes, especially with accents,
background noise, or technical vocabulary. Let users review/correct
transcripts where possible. Do not score accent or voice quality.
Provide an option to use text mode as an equivalent alternative.
13. Error handling and fallback behaviour
  Scenario                            Expected behaviour
  Invalid/non-PDF upload              Reject with a clear message; allow
another file.

  Scanned or unreadable PDF           Explain that text could not be
extracted; offer role-only
interview or OCR later.

  Groq rate limit                     Preserve state, show retry
guidance, and avoid duplicate
answer submission.

  Groq timeout/outage                 Retry safely within limits; allow
the user to resume later.

  Invalid LLM JSON                    Validate, attempt one repair, then
fail gracefully without inventing
scores.

  Beyond Presence unavailable         Offer text mode or a retry; do not
lose interview progress.

  Microphone permission denied        Explain how to enable it or switch
to text mode.

  STT low confidence                  Show transcript for correction
before evaluation.

  TTS failure                         Display the interviewer response as
text and continue if possible.

  Browser refresh                     Restore session state if session
persistence is enabled.
User exits early                    Save as incomplete and generate a
clearly labelled partial report if
enough answers exist.
14. MVP scope and phased roadmap
Phase 1 --- Foundation
- FastAPI project setup.
- Candidate details and role input.
- PDF upload and text extraction.
- Structured resume profile.
- SQLite database and session models.
Phase 2 --- Groq interview engine
- Groq API integration.
- Role/resume-based question plan.
- Text chatbot interview.
- Follow-up question logic.
- Store questions and answers.
Phase 3 --- Evaluation and report
- Rubric-based per-answer evaluation.
- Python weighted score calculation.
- Results dashboard.
- Print/download report.
- Error handling and test cases.
Phase 4 --- Video avatar
- Beyond Presence account/API setup.
- Create a temporary Managed Agent with the configured avatar and planned
  questions.
- Embed the hosted Beyond Presence call UI and handle browser permissions.
- Retrieve the transcript, associate answers with questions, and score them.
- Text fallback and device testing.
Phase 5 --- Hardening and deployment
- PostgreSQL migration.
- Private object storage if needed.
- Authentication or secure session links.
- Rate limiting and monitoring.
- Privacy deletion workflow.
- Deployment and end-to-end testing.
Recommended build order: Complete and test the text interview end to
end before integrating the avatar. This isolates LLM and evaluation bugs
from real-time audio/video integration.
15. MVP acceptance criteria
The MVP is ready for demonstration when all of the following are true:
1. A candidate can enter a name and target role.
2. A valid PDF resume can be uploaded and parsed.
3. The extracted resume profile can be reviewed or corrected.
4. The application generates a role-specific interview plan using Groq.
5. The candidate can complete a text interview with at least five
   questions.
6. Questions can reference resume projects or skills when those details
   are present.
7. Answers and evaluation results are stored against the correct
   interview.
8. The system generates category scores and a weighted overall score in
   Python.
9. The results page provides evidence-based strengths and actionable
   improvements.
10. A provider error does not silently lose the candidate's submitted
    answer.
11. API keys are not exposed to the browser or committed to Git.
12. A candidate can delete their interview data.
    13. Video mode uses the configured Beyond Presence Managed Agent with only
    the Beyond Presence API key and avatar ID; provider failures are reported
    without breaking text mode.
16. Testing strategy
Unit tests
- PDF validation and text extraction.
- Resume profile schema validation.
- Interview state transitions.
- Question count and sequence logic.
- Weighted score calculation.
- LLM JSON schema validation.
- File deletion and retention logic.
Integration tests
- FastAPI endpoints with a test database.
- Groq client using mocked responses.
- Beyond Presence adapter using mocked API responses.
- STT/TTS adapters using test fixtures.
- Upload failure and provider timeout scenarios.
End-to-end tests
- Candidate onboarding through text interview and report.
- Candidate onboarding with malformed PDF.
- Video permission denied and text fallback.
- Provider rate-limit handling.
- Early interview exit and partial report.
- Data deletion.
Example scoring test
Given category scores: - Technical: 4/5 - Communication: 3/5 -
Problem-solving: 4/5 - Resume/project: 4/5 - Behavioral: 3/5

The application should calculate:

(4/5 × 30) + (3/5 × 20) + (4/5 × 20) + (4/5 × 20) + (3/5 × 10) = 74/100

The final score must be calculated by backend code using the configured
weights.
17. Risks and dependencies
  Risk / dependency       Impact                  Mitigation
  Groq free-tier limits   Interview generation    Check live limits, keep
change                  may be throttled        model configurable, add
retry/backoff and text
fallback.

  Beyond Presence free    Video demos may run out Budget test sessions,
credits are limited     of minutes              monitor usage, make
video optional, retain
text mode.

  Beyond Presence API/SDK Integration work may    Isolate provider code
changes                 break                   behind an adapter and
pin/test SDK versions.

  STT errors              Candidate answers may   Show editable
be misrepresented       transcript; never score
voice/accent.

  Managed Agent           Video mode may not      Handle plan limits and
costs/limits            remain free             show provider errors.

  Resume parsing errors   Questions may be        Show extracted profile
irrelevant              preview and allow
corrections.

  LLM hallucination or    Candidate receives      Require evidence,
inconsistent scoring    misleading feedback     validate JSON, use a
fixed rubric, calculate
totals in Python.
Privacy exposure        Candidate data could be Minimise retention,
disclosed               restrict access, secure
files and delete on
request.
Cost reality check
- Groq: Has a free tier, but usage is rate-limited and
  model-specific. Free access is suitable for prototyping, not a
  promise of unlimited usage.
- Beyond Presence Managed Agent minutes and concurrency are subject to
  account plan limits. Treat any free allowance as limited and verify the
  current account terms before public launch.
- The managed video flow does not require separate LiveKit, STT, or TTS
  services. Hosting, database, and storage may still have separate costs.
18. Suggested Python project structure
ai-interviewer/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── security.py
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── candidates.py
│   │   │       ├── resumes.py
│   │   │       ├── interviews.py
│   │   │       ├── answers.py
│   │   │       ├── reports.py
│   │   │       └── video.py
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── services/
│   │   │   ├── resume_parser.py
│   │   │   ├── resume_analyzer.py
│   │   │   ├── interview_planner.py
│   │   │   ├── interview_engine.py
│   │   │   ├── evaluation_service.py
│   │   │   └── report_service.py
│   │   ├── providers/
│   │   │   ├── groq_provider.py
│   │   │   ├── beyond_presence.py
│   │   │   ├── stt_provider.py
│   │   │   └── tts_provider.py
│   │   ├── prompts/
│   │   └── db/
│   ├── tests/
│   ├── uploads/             # private; do not commit
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   └── App.jsx
│   └── package.json
│
├── .gitignore
└── README.md
Suggested backend dependencies
fastapi
uvicorn[standard]
groq
python-dotenv
pydantic
pydantic-settings
python-multipart
pymupdf
sqlalchemy
alembic
httpx
pytest
Add the selected Beyond Presence SDK/package, STT/TTS packages, and
PostgreSQL driver after confirming their current installation
instructions. Keep dependency versions pinned in the actual project.
Example environment file
APP_ENV=development
DATABASE_URL=sqlite:///./ai_interviewer.db

GROQ_API_KEY=replace_with_your_key
GROQ_MODEL=replace_with_current_supported_model

BEYOND_PRESENCE_API_KEY=replace_with_your_key
BEYOND_PRESENCE_AVATAR_ID=replace_with_avatar_id

# Configure the chosen speech providers separately.
STT_PROVIDER=groq
TTS_PROVIDER=your_selected_provider

MAX_RESUME_SIZE_MB=5
SESSION_RETENTION_DAYS=30
Never commit the real .env file. Commit only .env.example with
placeholder values.
19. Product success metrics
For a small MVP, track: - Percentage of users who complete onboarding. -
Resume parsing success rate. - Interview completion rate. - Average time
to generate a question. - Provider error and retry rate. - Percentage of
reports successfully generated. - User-rated usefulness of feedback. -
Percentage of candidates who retry after reviewing feedback.

Do not optimise the product around maximising candidate scores. Optimise
for useful, understandable, and actionable practice.
20. Open decisions before implementation
1. Frontend: React + Vite (recommended for a polished video UI) or
   Streamlit (faster prototype)?
2. Video architecture: Chosen — Beyond Presence Managed Agents; Groq plans
   questions and evaluates imported transcripts.
3. Video speech-to-text and text-to-speech: Chosen — handled by the hosted
   Beyond Presence Managed Agent.
5. Authentication: Anonymous session for MVP or user accounts?
6. Storage: Local files for local development; which private object
   storage for deployment?
7. Deployment: Which hosting platform and region will be used?
These decisions are recorded in the implementation README. The Beyond
Presence API key and avatar configuration have been verified; a live voice
conversation still requires browser microphone/camera permission and remains
subject to account plan limits.
21. Official documentation and references
Provider features, quotas, SDKs, and pricing can change. Recheck these
official sources during implementation.
- Groq documentation --- Quickstart:
  https://console.groq.com/docs/quickstart
- Groq documentation --- Python client libraries:
  https://console.groq.com/docs/libraries
- Groq documentation --- Supported models:
  https://console.groq.com/docs/models
- Groq documentation --- Rate limits:
  https://console.groq.com/docs/rate-limits
- Groq documentation --- Speech-to-text:
  https://console.groq.com/docs/speech-to-text
- Beyond Presence --- Developer documentation:
  https://docs.bey.dev/get-started
- Beyond Presence --- Managed Agent quickstart:
  https://docs.bey.dev/get-started/quickstart/managed-agent
- Beyond Presence --- iframe embedding:
  https://docs.bey.dev/integrations/web/iframe-embedding
- Beyond Presence --- Pricing: https://www.beyondpresence.ai/pricing
- Beyond Presence --- Help centre / API and product FAQ:
  https://www.beyondpresence.ai/help-center
End of PRD