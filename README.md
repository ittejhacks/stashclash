# 🏆 StashClash — Gen Z Savings & Investing Game

> *Turn saving into a competition. Turn investing into a flex.*

[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Flutter](https://img.shields.io/badge/Flutter-3.7+-02569B?logo=flutter&logoColor=white)](https://flutter.dev/)
[![Supabase](https://img.shields.io/badge/Supabase-Auth+DB-3ECF8E?logo=supabase&logoColor=white)](https://supabase.com/)
[![Gemini](https://img.shields.io/badge/Gemini_AI-Recommendations-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)

---

## 📌 Problem Statement

Gen Z knows they *should* save. They just don't.

Traditional banking apps are boring, preachy, and optimized for millennials. They use guilt. They use spreadsheets. They use jargon like "compound interest" without making it feel real. The result? **78% of Gen Z lives paycheck to paycheck**, and the savings gap is widening.

## 💡 Our Solution

**StashClash** gamifies savings and investing using the same dopamine loops that make social media addictive — but directs them toward building real wealth.

Instead of "save more", we say: **"Your vault balance is weak. Are you really going to let @priya outrank you?"**

### Core Loop
```
Save → Earn Points → Climb Ranks → Unlock Investing → Grow Wealth → Flex Status
```

---

## 🏗️ Architecture

```
stashclash/
├── backend/           ← FastAPI + Supabase PostgreSQL
│   ├── app/
│   │   ├── routers/   ← 15 API routers (28 endpoints)
│   │   ├── services/  ← Business logic layer
│   │   ├── models/    ← SQLAlchemy ORM models
│   │   ├── schemas/   ← Pydantic request/response contracts
│   │   ├── engine/    ← Scoring, leagues, streaks, fairness
│   │   ├── adapters/  ← Simulated finance + Supabase auth
│   │   ├── ai/        ← Gemini-powered fund recommendations
│   │   ├── seed/      ← Demo mutual fund data
│   │   └── scheduler/ ← Cron-compatible background jobs
│   ├── tests/         ← 45 unit tests
│   ├── Procfile       ← Railway deployment
│   └── requirements.txt
├── mobile/            ← Flutter 3.7+ (Riverpod + GoRouter)
│   └── lib/
│       ├── core/      ← Theme, network, routing, utils
│       ├── shared/    ← Models, providers, reusable widgets
│       └── features/  ← Auth, dashboard, vault, invest, etc.
├── railway.toml       ← Railway monorepo config
└── README.md
```

---

## ⚡ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Mobile** | Flutter 3.7+ | Cross-platform app (APK-ready) |
| **State** | Riverpod | Reactive state management |
| **Routing** | GoRouter | Declarative navigation + auth guards |
| **Backend** | FastAPI (Python 3.11+) | Async REST API |
| **Database** | Supabase PostgreSQL | Persistent storage |
| **Auth** | Supabase Auth + JWT | Email/password with token verification |
| **AI** | Google Gemini | Personalized fund recommendations |
| **Deployment** | Railway | One-click backend deployment |

---

## 🎮 Feature List

### Core Savings
- ✅ **Manual Save** — Add any amount to your vault
- ✅ **Simulated Round-ups** — Spend ₹47, we save ₹3 automatically (simulated)
- ✅ **Vault Balance** — Real-time balance tracking with transaction history
- ✅ **28-day Auto-Sweep** — Idle vault funds move to investments (cron-compatible)

### Investing
- ✅ **Mutual Fund Catalog** — 12 realistic Indian funds across risk levels
- ✅ **Lumpsum Investing** — Choose a fund, invest from vault
- ✅ **Portfolio Tracking** — Current value, returns %, NAV-based units
- ✅ **AI Fund Picks** — Gemini-powered recommendations based on league + risk profile

### Gamification
- ✅ **Drip Score** — Composite score: 40% savings + 40% streak + 20% early mover
- ✅ **League System** — Pocket / Grind / Hustle / Builder (income-fair matching)
- ✅ **Tier System** — Broke Era → Grinding → Building Different → Quietly Wealthy → Legacy Mode
- ✅ **Streak Tracking** — Daily save streaks with multipliers
- ✅ **Villain Arc** — Withdraw and face consequences (score penalty, streak reset, shame badge)
- ✅ **Redemption Arc** — Save for 7 consecutive days to clear villain status
- ✅ **Future Value** — "If you keep this up, you'll have ₹X at age 60"

### Social
- ✅ **Leaderboard** — Per-league rankings with percentile normalization
- ✅ **Squads** — Create/join friend groups for team competition
- ✅ **Notifications** — Achievement, streak, villain/redemption alerts
- ✅ **Wrapped** — End-of-cycle summary (like Spotify Wrapped for finances)

---

## 🔐 Finance Simulation — Honest Disclosure

> **This is a hackathon MVP. No real money is moved.**

| Feature | Status | What's Real | What's Simulated |
|---------|--------|-------------|------------------|
| Savings | ✅ Simulated | Score tracking, vault balance persistence | No bank transfer |
| Round-ups | ✅ Simulated | Correct math, vault crediting | No linked bank account |
| Investing | ✅ Simulated | NAV-based unit calculation, portfolio tracking | No BSE/NSE execution |
| Withdrawals | ✅ Simulated | Score penalties, villain arc triggers | No bank debit |
| AI Picks | ✅ Real | Gemini API with live inference | Disclaimer shown |

### What's production-ready
- User auth (Supabase)
- Database persistence (PostgreSQL)
- All calculations (scoring, normalization, future value)
- All game mechanics (streaks, leagues, tiers, penalties)
- API contracts (ready for live adapter swap)

### What needs live integration for production
- Bank account linking (Setu AA / Plaid)
- Payment settlement (Razorpay / Cashfree)
- BSE Star MF execution (for mutual fund orders)
- KYC verification
- SEBI compliance review

---

## 🚀 Local Setup

### Prerequisites
- Python 3.11+ with pip
- Flutter SDK 3.7+
- A Supabase project (free tier works)
- (Optional) Google Gemini API key

### 1. Clone & Configure

```bash
git clone <repo-url>
cd stashclash
```

### 2. Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env with your Supabase + Gemini credentials
```

**Required environment variables:**

| Variable | Source | Required |
|----------|--------|----------|
| `DATABASE_URL` | Supabase → Settings → Database → Connection string (add `+asyncpg` after `postgresql`) | ✅ |
| `SUPABASE_URL` | Supabase → Settings → API → Project URL | ✅ |
| `SUPABASE_ANON_KEY` | Supabase → Settings → API → anon/public key | ✅ |
| `SUPABASE_JWT_SECRET` | Supabase → Settings → API → JWT Secret | ✅ |
| `GEMINI_API_KEY` | Google AI Studio → Get API Key | ❌ (fallback to static recs) |

### 3. Run Backend

```bash
# Start the API server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Verify: open http://localhost:8000/docs
```

On first startup, the server will:
- Create all database tables
- Seed 12 demo mutual funds
- Log `✅ Database tables ready` and `🌱 Seeded 12 demo funds`

### 4. Mobile Setup

```bash
cd mobile

# Install Flutter dependencies
flutter pub get

# Configure environment
# Edit .env with your Supabase URL, anon key, and backend URL
# For Android emulator: API_BASE_URL=http://10.0.2.2:8000
# For physical device: API_BASE_URL=http://<your-LAN-IP>:8000

# Run on connected device/emulator
flutter run
```

### 5. Build APK

```bash
cd mobile
flutter build apk --debug
# Output: build/app/outputs/flutter-apk/app-debug.apk
```

---

## 🌐 Deployment (Railway)

### Backend Deployment

1. Push to GitHub
2. Go to [railway.app](https://railway.app)
3. New Project → Deploy from GitHub Repo
4. Railway auto-detects the `railway.toml` root directory config
5. Set environment variables in Railway dashboard:
   - `DATABASE_URL` (use Railway's Supabase plugin OR your Supabase connection string with `+asyncpg`)
   - `SUPABASE_URL`
   - `SUPABASE_ANON_KEY`
   - `SUPABASE_JWT_SECRET`
   - `GEMINI_API_KEY`
   - `ENVIRONMENT=production`
   - `DEBUG=false`
6. Deploy → Your API is live at `https://your-app.railway.app`

### Mobile → APK

Once backend is deployed:
1. Update `mobile/.env`:
   ```
   API_BASE_URL=https://your-app.railway.app
   ```
2. Build release APK:
   ```bash
   flutter build apk --release
   ```

---

## 🎬 Demo Flow (2–5 minutes)

For hackathon judges — follow this script to see the full product:

### Act 1: Onboarding (30 sec)
1. Open app → **Sign Up** with email + password
2. Complete onboarding: pick "Student", set income ₹5,000, source "Allowance"
3. Watch the **League Reveal** animation → "Welcome to Pocket League 🪙"

### Act 2: Saving (60 sec)
4. From Dashboard, tap **Save** → enter ₹100 → confirm
5. Watch vault balance update, streak increment, Drip Score change
6. Tap **Roundup** → enter ₹47 → see breakdown: spent ₹47, rounded ₹50, saved ₹3
7. Note: 2 saves done, streak = 2

### Act 3: Investing (60 sec)
8. Tap **Invest** tab → browse fund catalog
9. Tap **AI Pick** → see Gemini-powered recommendations with explanations
10. Pick a fund → invest ₹200 → confirm
11. Check portfolio card on Dashboard (invested amount, current value, returns %)

### Act 4: Consequences (45 sec)
12. Tap **Withdraw** → enter ₹50
13. Read the consequences preview: -15 Drip Score, streak reset, villain arc
14. Confirm withdrawal → see villain banner: "😈 The villain arc has begun"
15. Note: Drip Score dropped, tier may have changed

### Act 5: Social & Stats (45 sec)
16. Check **Leaderboard** → see per-league rankings
17. Check **Profile** → see stats grid, score history
18. Check **Wrapped** → animated cycle summary
19. Sign out from Settings

### Key Talking Points for Judges
- "All game mechanics are real — scoring, streaks, penalties, and leagues run actual calculations"
- "Finance rails are simulated but production-shaped — swap adapters to go live"
- "AI recommendations use Google Gemini with league-aware context"
- "The app handles 28 API endpoints with real auth and real persistence"

---

## 🧪 Testing

```bash
cd backend

# Run all tests (45 tests)
pytest -v

# Test categories:
# - Scoring engine: weighted formula, edge cases, consistency
# - League assignment: boundary values, student override
# - Adapters: roundup math, investment units, payment simulation
```

---

## 📊 API Endpoints (28 total)

| Category | Method | Endpoint | Description |
|----------|--------|----------|-------------|
| Auth | POST | `/api/v1/auth/register` | Idempotent user registration |
| Auth | GET | `/api/v1/auth/me` | Current user profile |
| Onboarding | POST | `/api/v1/onboarding/complete` | Submit onboarding + league assignment |
| Dashboard | GET | `/api/v1/dashboard` | Aggregated home screen data |
| Vault | POST | `/api/v1/vault/save` | Manual save |
| Vault | POST | `/api/v1/vault/withdraw` | Withdraw with penalties |
| Vault | GET | `/api/v1/vault/summary` | Vault stats |
| Roundups | POST | `/api/v1/roundups` | Simulated round-up |
| Transactions | GET | `/api/v1/transactions` | Paginated history |
| Funds | GET | `/api/v1/funds` | Fund catalog |
| Investments | POST | `/api/v1/investments` | Place investment order |
| Investments | POST | `/api/v1/investments/redeem` | Redeem investment |
| Investments | GET | `/api/v1/investments/portfolio` | Portfolio summary |
| AI | GET | `/api/v1/ai/suggest` | Gemini fund recommendations |
| Leaderboard | GET | `/api/v1/leaderboard/{league}` | Per-league rankings |
| Users | GET | `/api/v1/users/profile` | Detailed profile |
| Users | GET | `/api/v1/users/profile/history` | Score history |
| Squads | POST | `/api/v1/squads` | Create squad |
| Squads | POST | `/api/v1/squads/join` | Join by invite code |
| Squads | GET | `/api/v1/squads/{id}/members` | Squad members |
| Wrapped | GET | `/api/v1/wrapped` | Cycle summary |
| Notifications | GET | `/api/v1/notifications` | Notification feed |
| Notifications | POST | `/api/v1/notifications/read-all` | Mark all read |
| Admin | POST | `/api/v1/admin/sweep` | Trigger vault sweep |
| Admin | POST | `/api/v1/admin/recalculate-leaderboard` | Recalc rankings |
| Admin | POST | `/api/v1/admin/update-nav` | Simulate NAV update |
| Admin | POST | `/api/v1/admin/seed` | Seed demo data |
| Health | GET | `/health` | Health check |

---

## ⚠️ Known Limitations

- **No real bank integration** — All finance rails are simulated
- **Single-device sessions** — No multi-device sync (Supabase handles it, but app doesn't listen for changes)
- **No push notifications** — Only in-app notification feed
- **No KYC** — Required for production mutual fund execution
- **No rate limiting** — Would add in production
- **NAV is static** — Updated manually via admin endpoint (would use real BSE feed)

## 🛤️ Future Roadmap — Live Finance Rails

| Phase | Timeline | What Changes |
|-------|----------|-------------|
| **Phase 1: Bank Linking** | Month 1-2 | Setu Account Aggregator → real balance reads |
| **Phase 2: UPI Payments** | Month 2-3 | Razorpay → real vault deposits |
| **Phase 3: MF Execution** | Month 3-6 | BSE Star MF → real mutual fund orders |
| **Phase 4: KYC** | Month 2-3 | DigiLocker + PAN verification |
| **Phase 5: Scale** | Month 6+ | Multi-region, compliance, SEBI registration |

The adapter pattern means each phase is a **swap**, not a rewrite.

---

## 👥 Team

Built for IIIT Hackathon 2026

---

## 📄 License

MIT — Build on top of this. Make Gen Z rich.
