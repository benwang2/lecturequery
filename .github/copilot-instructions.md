# Copilot Instructions for lecturequery

## Project Overview
**lecturequery** is a full-stack monorepo in early development (v0.1.0) with Python backend and React TypeScript frontend. Both services are in bootstrap phase—focus on establishing robust patterns and infrastructure.

## Monorepo Structure

```
lecturequery/
├── backend/                    # Python 3.13+ Starlette/async backend
│   ├── main.py                # Starlette app & routes (POST /lectures, POST /lectures/{id}/transcript)
│   ├── src/
│   │   ├── __init__.py
│   │   ├── models.py          # SQLModel: Lecture, Transcript, TranscriptSegment
│   │   ├── database.py        # Async SQLite engine, get_session dependency, init_db()
│   │   └── schemas.py         # Pydantic: request/response schemas for validation
│   ├── pyproject.toml         # Dependencies (sqlmodel, sqlalchemy[asyncio], starlette, faster-whisper, etc.)
│   ├── .python-version        # Python 3.13+
│   ├── .pre-commit-config.yaml
│   ├── README.md              # Backend API documentation
│   └── .gitignore
├── frontend/                   # React + TypeScript + Vite frontend
│   ├── src/
│   │   ├── index.tsx          # React entry point
│   │   ├── App.tsx            # Root component (dark mode toggle)
│   │   └── index.css          # Tailwind globals
│   ├── index.html             # HTML template
│   ├── vite.config.ts         # Build config with React plugin
│   ├── package.json           # Node deps (vite, eslint, prettier, tailwind)
│   ├── tsconfig.json          # TypeScript strict mode
│   ├── .eslintrc.json         # ESLint + Prettier integration
│   ├── README.md              # Frontend setup and development
│   └── .gitignore
├── .github/
│   └── copilot-instructions.md
└── README.md
```

## Development Setup

### Quick Start (Full Stack)

```bash
# Backend (from ./backend)
cd backend
uv sync
pytest                # Run tests
task fmt              # Format code
task lint             # Type check + lint
pre-commit run --all-files

# Frontend (from ./frontend)
cd frontend
bun install           # or npm install
bun run dev           # Starts Vite on http://localhost:5173
bun run lint:fix
bun run format
```

## Backend Architecture

### Database Models (src/models.py)
- **Lecture**: id, title, description, created_at (timestamp)
- **Transcript**: id, lecture_id (FK), full_text, segments (JSON array of dicts)
- **TranscriptSegment**: Pydantic model for type-safe segment validation (start, end, text)

### Database Setup (src/database.py)
- Async SQLite via `aiosqlite` + SQLAlchemy (`sqlalchemy.ext.asyncio`)
- `engine`: Created with `create_async_engine()`, uses `NullPool` for SQLite compatibility
- `init_db()`: Creates tables on app startup
- `get_session()`: AsyncGenerator dependency yielding AsyncSession for request handlers

### API Endpoints (main.py)
- `POST /lectures`: Create lecture (title, description) → returns created lecture with id
- `POST /lectures/{lecture_id}/transcript`: Store Whisper transcription (full_text, segments array) → returns saved transcript with JSON segments

### Validation (src/schemas.py)
- **TranscriptCreateSchema**: Input validation (full_text + array of TranscriptSegmentSchema)
- **TranscriptResponseSchema**: Output format with model_validate support
- **LectureCreateSchema/ResponseSchema**: Lecture CRUD schemas

### Key Implementation Details
- All handlers use explicit type hints (AsyncSession, JSONResponse)
- Segments stored as JSON blobs in database for later query/retrieval
- Foreign key validation: transcript creation checks lecture exists before inserting
- Error handling: Returns 400 (bad request), 404 (not found), 201 (created)
- Session cleanup in `finally` blocks for reliable connection closure



### Frontend: React + TypeScript + Vite
- **Runtime**: Node.js 18+ (managed via package manager)
- **Package Manager**: Bun (recommended) or npm/yarn
- **Bundler**: Vite 5 with React plugin (hot module reloading)
- **Styling**: Tailwind CSS 3 + PostCSS (dark mode with `class` strategy)
- **Type Checking**: TypeScript 5.9+ in strict mode
- **Linting**: ESLint 8 + TypeScript parser
- **Formatting**: Prettier 3 (integrated with ESLint)
- **UI Components**: Headless UI (unstyled, accessible)

## Code Style & Quality Standards

### Backend (Python)

**Type Checking (Strict Mode)**
- All code must pass `pyright` in strict mode (`pythonVersion = "3.14"`, `typeCheckingMode = "strict"`)
- Explicitly type all function signatures and module-level variables
- Use `type: ignore` sparingly with explanatory comments

**Formatting & Imports**
- Line length: 88 characters
- Import ordering: alphabetical (ruff I001-I006)
- Run `task fmt` before committing

### Frontend (TypeScript + React)

**Type Safety**
- TypeScript strict mode enforced (`"strict": true`)
- No `any` types without justification
- React: Use `.tsx` for JSX files, `.ts` for logic

**Styling**
- Tailwind utility-first approach
- Dark mode variants via `dark:` prefix
- Component-level styles in same file as component

**Code Organization**
- `src/` contains React components and logic
- Import path alias: `@/*` points to `src/*`
- ESLint + Prettier pre-configured for harmony

## Critical Developer Decisions

### Backend
1. **uv as package manager**: Dependencies via `uv add` (dev: `uv add --dev`); never manually edit `uv.lock`
2. **Strict pyright**: Type safety non-negotiable; refactor instead of using `type: ignore`
3. **Pre-commit**: Run `pre-commit run --all-files` before pushing

### Frontend
1. **Vite for dev experience**: Hot module reloading, fast builds; replaces esbuild-only setup
2. **Tailwind with dark mode**: Uses `class` strategy; toggle persists to localStorage
3. **Bun package manager**: Recommended for speed; npm/yarn also supported
4. **ESLint + Prettier**: Integrated workflow; format on save and pre-commit

## Integration Points (Backend ↔ Frontend)

- **API Contract**: Frontend expects REST/GraphQL from backend (define in OpenAPI/schema)
- **CORS**: Backend must configure CORS for frontend origin (e.g., `http://localhost:5173` in dev)
- **Environment Variables**: Frontend `.env.local` (never commit); Backend `BACKEND_URL` in frontend config
- **Shared Types**: Consider generating TypeScript types from Python models (pydantic → TypeScript via openapi-generator)

## Common Patterns to Avoid

### Backend
- **Don't** manually pin versions; use `uv add` to update
- **Don't** commit `.venv/` or `*.pyc` (in `.gitignore`)
- **Don't** bypass `pyright` type checking
- **Don't** add files >2MB (pre-commit enforces)

### Frontend
- **Don't** use inline styles; use Tailwind utilities
- **Don't** import from `node_modules` paths directly
- **Don't** disable ESLint rules without justification
- **Don't** mix CSS-in-JS with Tailwind

## Extending the Project

### Adding Backend Features
1. Define types in main module
2. Write tests in parallel (pytest)
3. Run full checks: `pytest`, `task fmt`, `task lint`, `pre-commit run --all-files`
4. Commit only when all checks pass

### Adding Frontend Components
1. Create `.tsx` file in `src/` with TypeScript types
2. Use Tailwind for styling; add dark mode variants
3. Run: `bun run lint:fix`, `bun run format`
4. Commit when linting and formatting pass

### Cross-Stack Feature (e.g., API + UI)
1. Backend: Define API endpoint with types
2. Frontend: Call endpoint, define response types
3. Test both parts before merging
4. Document API contract in README or OpenAPI schema

## Repository Conventions

- **Commits**: Use conventional commits (`feat:`, `fix:`, `docs:`, etc.); see [conventional commits specification](https://www.conventionalcommits.org/en/v1.0.0/)
- **Line endings**: LF only (enforced by pre-commit)
- **No trailing whitespace** (pre-commit enforces)
- **Each service has independent dependency management** (backend: `uv.lock`, frontend: `package-lock.json` or `bun.lockb`)

---
**Last updated**: January 2026  
**Backend Key Files**: [backend/pyproject.toml](../backend/pyproject.toml), [backend/main.py](../backend/main.py)  
**Frontend Key Files**: [frontend/package.json](../frontend/package.json), [frontend/vite.config.ts](../frontend/vite.config.ts), [frontend/tsconfig.json](../frontend/tsconfig.json)
