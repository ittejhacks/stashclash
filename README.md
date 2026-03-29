StashClash — Gen Z Savings & Investing Game

Turn saving into a competition. Turn investing into something people actually care about.

Problem Statement

Gen Z understands that saving money is important, but most don’t act on it.

Traditional finance apps feel boring, overly complex, and disconnected from how young people think. They rely on spreadsheets, jargon, and guilt-driven messaging. As a result, a large portion of Gen Z lives paycheck to paycheck and struggles to build consistent financial habits.

Solution

StashClash makes saving and investing engaging by using elements of competition, progression, and social comparison.

Instead of telling users to “save more,” it creates an environment where users are motivated by rankings, streaks, and visible progress.

Core Loop

Save → Earn Points → Climb Ranks → Unlock Investing → Grow Wealth → Improve Status

Architecture
stashclash/
├── backend/           FastAPI + Supabase PostgreSQL
│   ├── app/
│   │   ├── routers/
│   │   ├── services/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── engine/
│   │   ├── adapters/
│   │   ├── ai/
│   │   ├── seed/
│   │   └── scheduler/
│   ├── tests/
│   ├── Procfile
│   └── requirements.txt
├── mobile/            Flutter (Riverpod + GoRouter)
│   └── lib/
│       ├── core/
│       ├── shared/
│       └── features/
├── railway.toml
└── README.md
Tech Stack
Layer	Technology	Purpose
Mobile	Flutter	Cross-platform app
State	Riverpod	State management
Routing	GoRouter	Navigation and auth control
Backend	FastAPI	Async API
Database	Supabase PostgreSQL	Data storage
Auth	Supabase Auth + JWT	Authentication
AI	Google Gemini	Recommendations
Deployment	Railway	Hosting
Features
Savings
Manual savings entry
Simulated round-ups
Vault balance tracking
Auto-sweep into investments
Investing
Mutual fund catalog
Lumpsum investing
Portfolio tracking
AI-based recommendations
Gamification
Score system based on savings and behavior
League system with fair grouping
Tier progression
Streak tracking
Penalties for withdrawals
Recovery system for consistency
Social
Leaderboards
Squad-based competition
Notifications
Periodic summaries
Finance Simulation

This is an MVP. No real money is involved.

Feature	Status	Real	Simulated
Savings	Yes	Balance tracking	No bank link
Round-ups	Yes	Correct math	No real transactions
Investing	Yes	Portfolio logic	No market execution
Withdrawals	Yes	Score effects	No bank debit
AI Picks	Yes	Model inference	Advisory only
Production Ready
Authentication
Database
Game logic
API structure
Needs Integration
Bank linking
Payment systems
Market execution
KYC
Compliance
Setup
Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
Mobile
cd mobile
flutter pub get
flutter run
Deployment (Railway)
Push to GitHub
Connect repo to Railway
Add environment variables
Deploy
Demo Flow
Sign up
Complete onboarding
Add savings
Try round-ups
Invest in a fund
Withdraw and observe impact
Check leaderboard and stats
API

28 endpoints covering:

Authentication
Savings
Investments
AI recommendations
Leaderboards
Notifications
Admin tools
Limitations
No real banking integration
No push notifications
Static market data
No compliance layer
Single-device optimization
Roadmap
Phase	Focus
1	Bank linking
2	UPI payments
3	Mutual fund execution
4	KYC
5	Scaling and compliance
Summary

StashClash transforms saving and investing from a passive task into an active, engaging system. It combines real financial logic with behavioral design to build consistent habits in users who would otherwise avoid traditional finance tools.
