# Account, store picker and merchant profile — implementation plan

**Goal:** account with owned/managed stores, custom store picker, `#profile` page with editable contact info.
**Spec:** `docs/plans/2026-12-12-account-profile-design.md`
**Execution:** in this session, phases back-to-back, tests as gate, one commit per phase.

## Global constraints

- Database only stores and serves; backend never opens SQLite; frontend gets everything over `/api/*`.
- Demo account `ACC-LEHA`: owner of `MCH-018`, `MCH-011`; manager of `MCH-003`, `MCH-005`.
- Bank account number leaves the backend as last 4 digits only.
- Only `contactEmail` and `address` are editable; source snapshot and engine untouched.

## Review focus

- Invalid or oversized contact input → 400, nothing stored.
- Store outside the account → 403 on profile and contact; unknown store → 404.
- Database holding views from before this change (no `profile`) → recomputed on start.
- Contact text containing HTML → shown as text.
- Restart keeps edited contact and does not overwrite the account.

## Phase 1 — database (`tests/database/test_server.py`)

Tables `accounts(account_id, name, email)`, `account_merchants(account_id, merchant_id, access 'owner'|'manager', position)`,
`merchant_contacts(merchant_id, contact_email, address, updated_at)`.

- `GET/PUT /accounts/{id}`: `{name, email, merchants: [{merchant_id, access}]}`; PUT replaces memberships, bad `access` → 400; GET adds `account_id`.
- `GET/PUT /contacts/{mid}`: `{contact_email, address}`; GET adds `merchant_id`, `updated_at`; missing → 404.

## Phase 2 — backend (`tests/backend/api/test_api.py`)

- `presentation/view_model.py`: `store()["profile"]` = `{legalName, tradeName, businessType, taxId, industry, city, district,
  address, vatRegistered, sizeBand, channels[], contactEmail, onboardedDate, bank{name, accountLast4, accountName, currency,
  openingDate, openingBalance}, contracts[{provider, method, rail, percentBps, fixedFee, commissionBps, paymentFeeBps,
  withholdingBps, slaDays, cutoffHour, from}]}` (contracts effective on `as_of`).
- `api/account.py`: demo account seed, contact validation.
- `api/server.py`: `GET /api/account` → `{account{id,name,email}, stores[{id,name,location,releaseId,access}]}`;
  `GET /api/merchants/{mid}/profile` → `{merchant_id, access, profile, contactUpdatedAt}`;
  `PUT /api/merchants/{mid}/contact` `{contactEmail, address}` (JSON content type required, else 415);
  `view().directory` = account stores; `sync()` recomputes when a stored view has no `profile`.
- `api/db_client.py`: `get_account`, `put_account`, `get_contact`, `put_contact`.

## Phase 3 — frontend (`tests/frontend/run.mjs`, then browser check)

- `js/lib/stores.js`: `groupStores(directory, query)` → `[{access, label, stores}]`, accent-insensitive on name/id/location.
- `js/components/store-picker.js` + `css/components/store-picker.css`: button + popover with search, arrow keys, Esc, outside click.
- `js/views/profile.js` + `css/views/profile.css`: account card, store list, four profile sections, contact form.
- `js/core/api.js`, `js/boot.js` (stores from `/api/account`), `js/state/router.js` (`#profile`), `js/components/chrome.js`
  (picker, settings button), `js/core/events.js`; drop old `.store-picker select` rules.

## Verify

`python -m pytest -q`; `node --test tests/frontend/run.mjs`; run the three servers and screenshot picker and profile page.
