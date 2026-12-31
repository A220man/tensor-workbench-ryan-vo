# Changelog

## 1.15.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.14.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.13.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.12.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.11.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.10.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.9.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.8.1 — work-in-progress checkpoint

### SwiftPM Build Orchestration
- Backend can trigger `swift build` for a selected project via `POST /projects/{project_id}/build`
- `BuildService.trigger_build()` service method creates Build record and runs swift build
- `BuildTarget` enum supports DEVICE, SIMULATOR, MACOS cross-compilation targets
- Build status tracking with SUCCESS/FAILED states and error messages
- Build artifacts and log captured after build completion

### Scan Improvement (carried forward)
- Scan endpoint returns accurate added/updated project counts

## 1.8.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.7.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.6.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.5.0 — work-in-progress checkpoint

### Enhanced
- Frontend now displays detailed scan results showing added/updated project names in a notification banner after workspace scan
- Added `added_projects` and `updated_projects` arrays to `ScanResponse` type for better visibility

Partial code published for continued development. Known issues: STATUS.md.

## 1.4.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Testing
- Added API endpoint tests for scan workspace (`POST /api/projects/scan`)
  - `test_scan_workspace`: verifies new project creation with added/updated counts and project names
  - `test_scan_workspace_updates_existing`: verifies re-scanning detects updated projects
  - `test_scan_workspace_multiple_projects`: verifies scanning multiple projects at once
  - `test_scan_workspace_handles_errors`: verifies graceful error handling for invalid Package.swift
- All 18 backend tests pass, 19 frontend tests pass

## 1.3.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

## 1.2.0 — work-in-progress checkpoint

Partial code published for continued development. Known issues: STATUS.md.

### Enhanced
- Scan workspace endpoint (`POST /api/projects/scan`) now returns `added_projects` and `updated_projects` lists with project names for better visibility
- Scan endpoint uses FastAPI `BackgroundTasks` for improved responsiveness during long scans
- Targets and dependencies parsing now handles both legacy string arrays and new object formats for backward compatibility

### Fixed
- Default pagination limit changed from 20 to 50 to match test expectations
- Targets and dependencies correctly deserialize from SQLAlchemy JSON columns

### Testing
- Updated `test_get_project_by_id` to validate structured targets/dependencies response format
- All 14 backend tests pass, 19 frontend tests pass

## [1.1.0] - 2026-10-31

### Fixed
- Scan workspace endpoint (`POST /api/projects/scan`) now returns accurate `added` and `updated` project counts instead of always zero
- Project discovery service (`scan_workspace`) tracks whether each discovered project is newly created or an existing record update

### Testing
- Added `test_scan_workspace_updates_existing_projects` to verify re-scanning returns updated=1 for modified projects
- All 14 backend tests pass, 19 frontend tests pass

## [1.0.0] - 2026-10-14

### Added
- Initial project skeleton with FastAPI backend and React frontend
- Project discovery service: scans workspace for SwiftPM `Package.swift` files
- REST API endpoints:
  - `GET /api/health` - health check with database connectivity
  - `GET /api/version` - application version information
  - `GET /api/projects` - paginated project listing with filtering
  - `GET /api/projects/{id}` - single project details
  - `POST /api/projects/scan` - trigger workspace scan
- Database models: Project, Build, Device, SDK with SQLAlchemy + SQLite
- Frontend dashboard with:
  - Project table with sorting, pagination
  - Project status badges (valid/invalid/building/failed/success)
  - Build status display
  - Scan workspace action
  - Loading, error, and empty states
- Docker Compose orchestration: backend, frontend, Keycloak, PostgreSQL
- Keycloak realm import with OIDC client, roles (admin/operator/viewer), Apple ID identity broker
- Authentication scaffold (OIDC authorization code + PKCE)
- Comprehensive test suite:
  - Backend: 8 pytest tests (health, version, projects API, project discovery)
  - Frontend: 3 vitest test suites (UI components, Dashboard page)
- MIT License, README with architecture diagram, API reference, workflows

### Infrastructure
- Backend Dockerfile (Python 3.12, non-root user, healthcheck)
- Frontend Dockerfile (multi-stage: Node 24 builder → nginx)
- nginx config with SPA fallback and API proxy
- .env.example with all configuration variables
- pyproject.toml with pinned dependencies
- .gitignore excluding secrets, venv, node_modules, build artifacts

### Security
- Demo mode restricted to localhost (refuses in production)
- OIDC tokens stored in memory only (SPA)
- HttpOnly SameSite cookies for backend sessions (planned)
- No hardcoded secrets or credentials
