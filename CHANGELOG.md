# CHANGELOG

## [0.2.0] - 2026-12-24

### Changed
- All results now come from SUMO runs. The earlier typed-in and synthetic comparison numbers were removed.
- The dashboard replays a recorded simulation and can start new ones.
- Forecast models are trained on four full days and tested on a fifth.

### Fixed
- The road network was invalid and could not be loaded by SUMO.
- The adaptive controller switched directions without yellow and all-red, and ignored the maximum green time.
- Waiting time was read only at the last moment of each trip.
- The video detector invented vehicles when YOLO was not installed.

## [0.1.0] - 2026-08-25

### Added
- Phase 0: Repository structure created
- All documentation files (ARCHITECTURE, PROJECT_REQUIREMENTS, PROJECT_PLAN, etc.)
- docker-compose.yml skeleton
- .env.example
- .gitignore
- AGENTS.md
- Python package __init__.py placeholders
