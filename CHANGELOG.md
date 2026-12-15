# Changelog

## 0.9.1 — 2026-12-15

- **Health tracking can now be toggled after setup** via *Configure* on the integration (options flow) — no more re-adding the integration to change the choice made during setup. Disabling cleanly removes the health entities from the registry; locally stored treatment data may be lost when toggling off.

## 0.9.0 — 2026-12-15

- **Health tracking is now optional** (#1, thanks @GuentherAtThePhone): a new setup step lets you skip the local deworming/flea/vet entities entirely. Existing installations keep them enabled.
- **Machine-friendly media and events** (#3, thanks @Raouzer):
  - Media browser titles now carry a sortable ISO timestamp with year (`2026-12-02 06:37:12 – name`, 🐭 marks prey) — sorting by name stays chronological across month and year boundaries
  - New `media_content_id`s end in a sortable, language-independent segment: `…/<bundle_id>/<YYYY-MM-DD_HH-MM-SS>[_prey]`; previously saved IDs stay playable
  - New sensors **Last video** and **Last prey video** (timestamp) with `media_content_id`, `prey` and `bundle_id` attributes — build a "latest clip" card without parsing titles
  - The flap event now also carries `prey` and `media_content_id` attributes
- **Statistics metadata now sets `unit_class`** (#2, thanks @gjohansson-ST) — silences a Home Assistant deprecation that will become an error. Minimum Home Assistant is now **2025.11**.

## 0.8.7 — 2026-12-15

- **Default cloud poll interval raised from 60 s to 300 s** (#4, contributed by Flappie themselves — thanks!). Flap events only become visible in the cloud ~5–10 minutes after a pass anyway, and across all installations the shorter interval multiplied backend load without buying real latency. Please update so the unofficial API stays a welcome guest.

## 0.8.6 — 2026-08-14

- Prey lock duration slider now spans **1–60 minutes** — exactly the range the cloud accepts, so the dynamic maximum from 0.8.5 is gone

## 0.8.5 — 2026-08-14

- **Fixed: the prey lock duration could be set to values the cloud rejects.** The API caps `prey_timed_lock_duration_seconds` at 3600 s and answers anything above with HTTP 422; the entity used to offer up to 86400 s. The slider now never exceeds 60 minutes, even when a longer value is read back from the cloud

## 0.8.4 — 2026-08-14

- **Prey lock duration is now a slider in minutes** (1–10) instead of a seconds input box — the cloud keeps storing seconds, the entity converts. If the app holds a longer duration (its default is 15 min), the entity raises its own maximum to that value so the setting stays visible and adjustable

## 0.8.3 — 2026-08-14

- **French and Italian translations** (`translations/fr.json`, `translations/it.json`) — Flappie is a Swiss product, so German, French and Italian users are now covered in their own language
- Removed a duplicate `cat_weight` key in `strings.json`

## 0.8.2 — 2026-08-14

- CI runs the full HACS validation without the `brands` exception (the shipped brand icon satisfies the check) — prerequisite for the listing in the HACS default store

## 0.8.1 — 2026-08-14

- Ship the brand icon directly with the integration (`brand/icon.png`, supported since Home Assistant 2026.3) — the “icon not available” placeholder in the integrations page and HACS is gone. The home-assistant/brands repository no longer accepts icons for custom integrations.

## 0.8.0 — 2026-08-14

- Treatment intervals are now capped at **12 months** and use a slider (values above 12 are clamped on restore)
- New config switches on the cat door device:
  - **Treatments: link cats** — a date/interval entry applies to all cats at once
  - **Treatments: combo product (worms & fleas)** — deworming and flea treatment are maintained together (spot-on combo products)
  - Both combinable; every affected cat/treatment gets its own `flappie_health_updated` event (and thus its own calendar entry)

## 0.7.1 — 2026-08-14

- New event **`flappie_health_updated`** fired only on real user changes to the health tracker (never on restore after a restart) with `cat_name`, `health_type`, `last`, `interval_months` and `next_due` — the reliable trigger for calendar automations. Triggering on the *next due* sensors instead creates duplicate calendar entries on every Home Assistant restart.

## 0.7.0 — 2026-08-14

- New **Days until …** sensor per treatment (negative = overdue) — enables numeric dashboard conditions such as traffic-light colouring (red overdue, orange ≤ 14 days, green otherwise)

## 0.6.0 — 2026-08-14

- **Cat health tracking** per cat for deworming, flea treatment and vet visits: settable *last treatment* date, per-cat *interval in months* (defaults: 3/1/12), computed *next due* date and a *due* binary sensor for automations. Values are stored locally in Home Assistant (restart-safe) — the Flappie cloud has no such data.

## 0.5.0 — 2026-08-14

- New per-cat sensors: **Birthday** (date), **Age** (years), **Breed** and **Gender** (translated enum) — previously only available as attributes on the weight sensor

## 0.4.2 — 2026-08-14

- Fixed: cloud timestamps are timezone-naive **local time** (the device's `zone_info`), not UTC — all event timestamps were shifted by the UTC offset (e.g. +2 h in CEST). Verified against a real flap passage. Timestamps are now interpreted in Home Assistant's local timezone.
- Documented the cloud's processing latency (~5–10 min from flap passage to visibility in app/API)

## 0.4.1 — 2026-08-14

- Fixed: prey statistics series from the cloud is returned newest-first; cumulative sums are now computed in ascending order (charts showed negative bars before)

## 0.4.0 — 2026-08-14

- Long-term statistics: `flappie:activity_daily` (events per day, 7-day backfill, then continuously extended) and `flappie:prey_daily` (full history since device registration)
- New sensors: *Events today* and *Prey today* (reset at local midnight)
- Daily counts are computed client-side by paginating the event list — the backend ignores the documented `fromCreatedAt`/`toCreatedAt` filters

## 0.3.0 — 2026-08-14

- *Last prey event* sensor now reads the persistent `latest_prey_detection` field from the cloud dashboard (the event list expires after 7 days and lost older prey events)
- Four image entities *Event 1–4* for dashboard picture cards
- Media source: recent event videos playable in the HA media browser with fresh signed URLs on demand
- RFID switch disabled by default (the vendor states the door does not read microchips; the backend flag's effect is unknown)

## 0.2.0 — 2026-08-14

- Cat profiles become HA devices with weight sensor (breed, gender, birthday as attributes) and avatar image
- Image content type derived from the file extension (the CDN reports `binary/octet-stream`)

## 0.1.0 — 2026-08-14

- Initial release: config flow with re-auth, lock, door-mode select, settings switches and number, sensors, binary sensors, last-event image, event entity, German and English translations
