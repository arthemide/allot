# Review - Afer bookmarklet source and `by_amount`

Scope: the staged changes on `feat/bourso-connector` (Afer read in the browser, `/import` preview page, `/assets/imports*` endpoints, `source_account` / `source_line` tables, `is_fractional` replaced by a stored `by_amount` flag).

## P0 - blocking

- [x] 1. The bookmarklet cannot work. `SourceBookmarklets.svelte` calls `run(readAfer, origin)` without the `io` argument, so `io.here` / `io.fetch` are undefined and the `catch` crashes on `io.say`. `afer.ts` `read` depends on module-level helpers that do not survive `toString()` serialisation. The category XPath in `afer.ts` is invalid (the `.replace('has-class', ...)` leaves `("o-product-tab-category")` behind).
- [x] 2. No migration for `asset.by_amount`: `init()` only runs `CREATE TABLE IF NOT EXISTS`, so on an existing database `add_asset` / `update_asset` fail with `no such column: by_amount`.
- [x] 3. `POST /assets/imports` always fails: `source_sync.place` subscripts the `PendingChoices` model (`pending(...)["accounts"]`), the `TypeError` is swallowed by `except (ValueError, Exception)` and returned as a 422. Also fixed with it: `pending` read `line.label` on a `SnapshotLine` (`name`), so the preview crashed too, and `ImportedLine.isin` was required, so a line mapped by hand failed the response validation.

## P1 - functional bugs

- [x] 4. `by_amount` gets lost: the Python `Position` does not expose it, so the front sends `undefined` on every weight edit and the flag is reset to `False`. `portfolio_import.apply_snapshot` calls `update_asset` without it when moving an asset between envelopes. No UI sets it.
- [x] 5. Allocation regression: dropping `is_fractional` turns crypto pairs (`ETH-USD`...) and assets already traded in fractions into whole-share assets. Existing rows need a backfill from the former rule.
- [x] 6. Mapping a line to a ticker not yet tracked violates the `source_line.symbol -> asset(symbol)` foreign key: the asset is only created later, in `apply`.
- [x] 7. `_resolve` takes the first `prices.search(row.symbol)` hit, which can be another symbol than the one the user chose. `currency = None` is a dead variable (ruff F841). Fixed: the hit is only used if its symbol is the chosen one, for its currency. (Not a ruff error after all: the variable is reassigned further down.)
- [x] 8. `place` then `apply` is not transactional. (`except Exception` narrowed to `ValueError` with 3.) Not an issue on reflection: the choices and the positions are absolute values, so re-running the import after a failure lands on the same state.
- [x] 9. An authoritative import zeroes every other asset of the envelope it is placed in (`_zero_sold`): placing an Afer account in an envelope shared with manual or Bourso assets wipes them. Fixed: `apply_snapshot(scope=...)`, a source only zeroes the assets its lines map to. An account read with no line at all zeroes nothing, which protects against a site change.

## P2 - design and debt

- [x] 10. The import backend is not wired to the front (still "Preview only") yet exposed and writing. Dead, untested code that may break the 90% coverage gate. Consider a separate PR. Done: `/import` asks the envelope of each new account and the ticker of each new line (with a search), then imports; the report is shared with BoursoBank (`ImportReportView`).
- [x] 11. No tests for `source_sync`, the `/imports` routes, the `source_*` SQL functions, `registry`, `afer.ts`. The removed fractional tests were not replaced by `by_amount` ones. Done along the way: `test_source_sync.py`, `bookmarklet.test.ts`, the migration and `source_*` SQL tests, `TestBoughtByAmount`.
- [x] 12. `by_amount=True` is hard-coded in `source_sync.by_account`, ignoring `SourceLine.by_amount` (`PositionRow` does not carry it). Fixed: `PositionRow.by_amount` carries it.
- [x] 13. Lines without a quantity (euro fund) become "cash" and vanish silently, skewing the allocation of an assurance vie. Done (shown, not written): the report carries `available`, the amounts without units of the placed accounts, Afer's euro fund as BoursoBank's cash balance.
- [x] 14. Inconsistent PRUM: `payload.ts` prefers `invested / quantity`, the backend prefers `unit_cost`; the `/import` page recomputes it inline instead of calling `prum()` and prints a raw float. Fixed: unit cost first everywhere; `/import` calls `prum()` through `formatMoney`.
- [x] 15. `source_account` duplicates `bank_account` for Bourso. `ON DELETE CASCADE` on the envelope drops the placement when `prune_empty_envelopes` removes an empty envelope. Done: `bank_account` and `bank_sync.py` are gone, BoursoBank goes through `source_sync` under the `bourso` source; `init()` moves the existing placements over. `PendingAccount` merged into `AccountChoice`. The cascade on the envelope is kept on purpose: an account whose envelope is gone is asked about again.
- [x] 16. `lib/afer/payload.ts` is used by the generic `/import` page but `decode` only accepts `source === "afer"`. Fixed: moved to `lib/sources/payload.ts`, any non-empty source accepted, the backend checks it.
- [x] 17. Done: each source declares its `hosts`, and `/import` writes nothing before the user clicks Import.

## P3 - minor

- [x] 18. Every page is fetched twice by the `run` wrapper; the `void page` comment makes no sense.
- [x] 19. Unused `kind` in `registry` (the dead code in `afer.ts` is gone with 1). Done: `kind` replaced by `owns_envelope`, which `source_sync.apply` reads to decide how far a sync zeroes.
- [x] 20. `#each ... (line.label)` in `/import` crashes on duplicate labels (`each_key_duplicate`). Fixed: keyed by index.
- [x] 21. Formatting not applied (`SourceBookmarklets.svelte` import indent, `http.ts`, one-line `afer.ts`); untyped `place(placements: list, ...)`; imports inside functions. Fixed for `http.ts`, `api.ts`, `payload.ts`, `place`, the in-function imports. The front has no formatter configured.
- [x] 22. `ConnectorSync` no longer shows "Action needed" visually, and the sr-only "in progress" text is gone. Fixed: a dot on the logo, and the sr-only text says busy / action needed again.
- [ ] 23. Unrelated changes mixed in (shortened button labels, README, lockfile, the `by_amount` refactor): split into commits or PRs. Lockfile and toolbar are now their own commits; `by_amount` and Afer share files too closely to split without rewriting.

## Added after the review

- [x] 24. `importPreview` sent `{ snapshot }` while the route takes the snapshot itself as its body: every preview call would have been a 422.
- [x] 25. The reading travels in the URL fragment: it is never sent to a server, but the full URL, amounts included, is written to the browser history (and synced with it) before `replaceState` cleans it. Hand it over by `postMessage` to a window opened at the click instead. Done: the click opens the Allot tab, which says it is ready; the reading is posted to it, to Allot's origin only, and `/import` only takes it from its opener when the origin is one of the source's `hosts`. If the tab never answers within 2 minutes (a site that severs its pop-ups), the launcher falls back to the fragment.
- [x] 26. Before going public: the Afer and BoursoBank logos are their owners' images; the XPaths come from woob's LGPL module, credit it explicitly; state in the README that Allot is not affiliated with Afer and that the user reads their own data in their own session (done). Done: logos replaced by lucide icons (`Landmark` for BoursoBank, `ShieldCheck` for Afer), woob credited in `afer.ts` and in the README licence section, trademark and non-affiliation notice in the README.

## Second review pass

- [x] 27. Recording a fractional trade no longer switched an asset to buying by amount, as the former rule did for the note: `POST /transactions` now sets the flag on a fraction.
- [x] 28. A BoursoBank sync zeroed the Afer funds of an envelope it shares. Settled by forbidding it: `place` refuses an envelope another source already syncs into, and the preview no longer offers it. The bank dialog stays on the envelopes after such a refusal (new "Start over" button) instead of sending the user back to the bank login.
- [x] 29. `/import` upper-cased the envelope names, so an offered `Assurance vie` became a new `ASSURANCE VIE` envelope.
- [x] 30. P1 - The same fund in two Afer contracts: the last one overwrites the first (`source_line` keyed by label, no aggregation per symbol). Done: lines of one asset in one envelope are added up (PRUM weighted), Bourso included; a fund held by accounts in two envelopes is refused at placement, and held back unresolved if it shows up later.
- [x] 31. P1 - The ticker guess pre-fills another fund's ticker: every Afer label shares "afer", and the guess searches every envelope. Done: the words most labels share and the source's name are ignored, tickers another line already has are never guessed, and the guess is only offered as a hint, no longer pre-filled.
- [x] 32. P1 - An Afer import moves an asset out of another envelope and overwrites its position (`authoritative` move branch runs for a non-owning source); Bourso then moves it back. Done: a source that does not own its envelope never moves an asset; a mapping to an asset tracked in another envelope is refused, and an existing one is reported `elsewhere` and left alone.
- [x] 33. P1 - A mapped fund read without a quantity (site change on "Nombre de parts") becomes an amount and gets zeroed. Done: a fund already mapped and read without units is held back unresolved, which zeroes nothing, and is not counted as available.
- [x] 34. P2 - `/assets/imports` accepts `source: "bourso"`: a crafted fragment plus one click zeroes a Bourso envelope. Restrict the endpoints and the page to browser sources. Done: `in_browser` in the registry; `/assets/imports*` answer 404 for a server source, and the fragment path of `/import` refuses one too.
- [x] 35. P2 - A blank ticker or envelope means "left out" for good, with no way to undo; make "leave out" explicit and add a reset. Done for the lines: blank is asked again, "Leave out" is an explicit checkbox. Accounts keep the bank dialog's rule (empty leaves out); undoing that still needs a reset.
- [x] 36. P3 - The `by_amount` migration is not atomic (ALTER autocommits before the seeding). Done: one explicit transaction around the upgrades.
- [x] 37. P3 - A ticker typed in lowercase creates a second asset. Done: tickers are upper-cased when chosen.
- [x] 38. P3 - Every import re-searches every mapped line at `limit=10`. Done: a ticker already tracked takes its currency from the asset, without a search.
- [x] 39. P3 - README: line 18 still describes the former fractional rule; the Afer paragraph says "never through a URL" despite the fallback. Done.
- [ ] 40. P3 - A session expiring on `/import` loses the reading (the page unmounts, the bookmarklet stopped listening).
- [x] 41. P3 - No `frame-ancestors` / `X-Frame-Options` header. Done: `X-Frame-Options: DENY` and `frame-ancestors 'none'` on every answer.
- [x] 42. Change an asset's Yahoo ticker: `PUT /assets/{symbol}/symbol` moves the trades, the opening position, the settings and the source mappings to a ticker Yahoo lists, in one transaction; "Change ticker" next to "Opening position".
