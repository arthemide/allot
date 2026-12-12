# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---
## [0.13.0] - 2026-12-12

### Other

- bump the front group across 1 directory with 11 updates
- bump tailwind-variants from 3.3.1 to 4.0.2 in /front
- bump the front group in /front with 6 updates
- bump softprops/action-gh-release
- bump python from 3.14-slim to 3.15-slim
- bump the front group in /front with 8 updates
- bump softprops/action-gh-release
- bump the front group in /front with 8 updates
- bump alpine from 3.24 to 3.25
- bump the front group in /front with 7 updates

## [0.12.0] - 2026-11-02

### Added

- ask the ticker of every new line, BoursoBank included

## [0.11.1] - 2026-11-01

### Fixed

- exact Afer units, an assurance vie bought by amount

## [0.11.0] - 2026-10-27

### Added

- read BoursoBank positions into Allot
- load woob modules locally, no network at runtime
- resolve Bourso lines without ISIN by hand
- read Afer in the browser, buy by amount as a stored flag
- import a browser reading from /import
- hand the reading over by postMessage, drop the brand logos
- change an asset's Yahoo ticker, its history kept

### Changed

- drop the Playwright path
- move manual resolution and broker identity out
- give BoursoBank its own subpackage, keep sync models in schema
- compact the toolbar, BoursoBank behind its logo
- one sync and one table for every source, report amounts without units

### Fixed

- handle interrupted Bourso authentication
- resolve Bourso positions by ISIN
- tolerate missing quotes in summary, skip browser tests without playwright
- import Bourso lines without a cost basis
- replace $ by # for new sveltekit version
- keep recorded trades, place bank accounts explicitly
- speak only for the source's own assets, keep the chosen ticker
- check the source's domain, align the import preview with the backend
- a fractional trade switches its asset to buying by amount
- one source per envelope
- one asset per line choice, nothing zeroed on a doubtful reading
- drop the early source_line key to asset on boot

### Other

- refresh the woob boursorama module from woob's signed repository
- drop .gitignore lines already covered by data/

### Revert

- move the native-currency rows to their own PR

## [0.10.0] - 2026-10-27

### Fixed

- show asset rows in their native currency
- change node from 22 to 26

### Other

- bump the front group in /front with 5 updates
- bump the python group with 2 updates
- bump @sveltejs/kit from 2.70.3 to 3.0.1 in /front
- migrate front to SvelteKit 3 and adapter-static 4
- bump the python group across 1 directory with 3 updates
- bump the front group across 1 directory with 6 updates

## [0.9.0] - 2026-10-04

### Other

- bump the front group in /front with 3 updates
- bump ruff from 0.16.7 to 0.16.8 in the python group
- bump the python group with 4 updates
- bump the front group in /front with 4 updates
- update version to 0.9.0 in package files

## [0.8.0] - 2026-09-22

### Fixed

- conditionally render release notes link based on demo state

### Other

- let the changelog keep what was written by hand
- bump the front group in /front with 5 updates
- bump the python group with 2 updates
- update version to 0.8.0 in package files

## [0.7.1] - 2026-09-14

### Added

- a /demo page running the whole app in the browser (#50)

## [0.7.0] - 2026-09-14

### Other

- bump the front group in /front with 2 updates (#47)
- bump the python group with 2 updates (#49)
- bump typescript from 5.9.3 to 6.0.3 in /front (#48)

## [0.6.1] - 2026-09-08

### Other

- update version to 0.6.1

## [0.6.0] - 2026-09-08

### Other

- bump softprops/action-gh-release from 3.0.2 to 3.0.3 in the actions group (#44)
- bump ruff from 0.16.4 to 0.16.5 in the python group (#42)
- bump @lucide/svelte from 1.38.0 to 1.39.0 in /front in the front group (#41)
- bump alpine from 3.21 to 3.24 (#40)
- update version to 0.6.0

## [0.5.1] - 2026-09-04

### Changed

- move the allocation off dictionaries (#35)

### Fixed

- asset selection and dialog widths (#36)
- truncate long asset labels (#39)

## [0.5.0] - 2026-09-04

### Added

- update favicon and enhance layout with title and navigation link
- envelope cash and calendar feed (#34)

## [0.4.0] - 2026-09-01

### Other

- bump the actions group across 1 directory with 10 updates (#23)
- bump ruff from 0.16.3 to 0.16.4 in the python group across 1 directory (#22)
- bump node from 22-alpine to 26-alpine (#21)
- bump the front group in /front with 8 updates (#24)
- bump @lucide/svelte from 0.561.0 to 1.35.0 in /front (#25)
- bump python from 3.12-slim to 3.14-slim (#20)
- bump vite to 8.2.2 and vite-plugin-svelte to 7.3.0 (#32)

## [0.3.0] - 2026-08-30

### Added

- close the app down enough to put it on a domain (#31)

## [0.2.2] - 2026-08-30

### Tests

- cover the routes and the SQLite layer (#30)

## [0.2.0] - 2026-08-29

### Added

- bundle Litestream in the image and fix the healthcheck budget (#28)

## [0.1.0] - 2026-08-29

### Added

- initialize front-end project
- add Docker support and improve logging configuration
- add configuration files for sandbox environment and update Docker setup
- add ui components
- add API calls and db
- change parts to shares in stock model and update related components
- update stock table and related services
- implement stock search functionality with autocomplete feature
- update Dockerfiles and docker-compose for shared package integration
- add documentation and task files for project setup, testing, and architecture
- add claude flow context
- add task descriptions for Value Objects, validation, repository interfaces, domain entities, domain events, Unit of Work, and bounded contexts
- update Dockerfile for DCA bot, add auto-start commands, and enhance Makefile help output
- enhance DCA bot with crash and misfire notifications, add grace period for missed executions, and update Docker configurations
- update task priorities and add implementation notes for various tasks
- implement database health check and retry mechanism across repositories
- make DCA strategy parameters configurable via environment variables
- Enhance API and bot tests with new fixtures and coverage
- add regression tests for transaction accessibility after session closure
- move test cov to more than 80 everywhere
- new tasks
- update Makefile for database backup and restore, add API README, and modify docker-compose for image builds
- make sure a bot visualization page exists (#13)
- add currency handling and unique constraints for stock symbols (#16)
- implement automated stock alerting system with email notifications (#17)
- implement position reconciliation and commission handling in DCA bot
- on-premise deployment with tagged releases and GHCR images (#19)

### Changed

- remove ConfigManager from config page and update layout in main page

### Fixed

- remove popover component and add dark mode
- update Makefile to include migrations in up command
- correct volume name for front-end node modules in shared volumes configuration
- update workflow to use backend directory for caching and dependencies
- ci (#15)
- update repository links in CONTRIBUTING and README files
- lint code

### Other

- update with Python version and switch from poetry to uv
- remove .gitignore file from backups directory

### Refacto

- code structure for improved readability and maintainability
- continue refactoring
- remove old files

