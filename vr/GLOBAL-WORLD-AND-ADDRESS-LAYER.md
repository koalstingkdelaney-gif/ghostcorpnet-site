# GhostCorp Global World and Address Layer

## Product direction

GhostCorp's VR environment is intended to become a navigable digital counterpart to the real world: countries, regions, cities, streets, buildings, and business interiors. The website, PC, mobile, and VR clients must resolve to the same place and storefront records.

Every public building should display its street address above the structure when a verified address is available. Labels must be readable at an appropriate distance, avoid obscuring one another, and expose more detail when approached. Buildings with no verified address must not receive invented labels.

## Current code increment

- `vr/world-addresses.js` adds a bounded Three.js renderer for verified, published building records.
- `vr/index.html` loads the address layer into the existing VR world.
- `vr/world-buildings.json` defines the feed contract and currently contains an empty building list.
- Records are rejected unless they have a stable ID, address, local-world position, licensed source, license identifier, verified status, and published status.
- The renderer caps each payload at 500 buildings and keeps the existing VR scene usable when the feed is unavailable.

This is an address-label rendering foundation, not a populated world map. No real-world building dataset, geocoder, tile provider, 3D building source, or live geographic ingestion service is connected by this commit.

## Building record contract

Each published record must contain:
- `id`: stable source/business building identifier
- `address`: verified postal street address
- `locality`, `region`, `country`: display location
- `world_position`: [x, y, z] in GhostCorp-local meters, produced by a documented geographic-to-world transform
- `dimensions`: optional [width, height, depth] in meters
- `verification_status`: `verified`
- `publication_status`: `published`
- `source`: source/provider name
- `license`: applicable data license/terms identifier

The production ingestion adapter must retain latitude/longitude, source feature IDs, timestamps, positional accuracy, attribution requirements, and data lineage even if those fields are not rendered in the VR client.

## Global data pipeline still required

1. Select lawful, affordable/free-first global address, road, building-footprint, and optional 3D-building sources. Review geographic coverage, update frequency, attribution, redistribution, and commercial-use terms before use.
2. Build a backend ingestion and normalization service with caching, source provenance, rate limits, deduplication, and update/delete handling.
3. Add geographic coordinate transforms and regional streaming so the client loads nearby tiles/buildings instead of attempting to load the planet at once.
4. Support multiple tenants in one building, malls, campuses, mixed-use properties, home-business privacy, disputed addresses, and opt-outs.
5. Connect the canonical building/storefront IDs to web search, directory pages, commerce, and the VR world.
6. Add map navigation, address search, route/teleport transitions, and PC/mobile/controller accessibility.
7. Add business claim verification and paid storefront upgrades only after checkout, fulfillment, refunds, and payment reconciliation are verified end to end.

## Accuracy and privacy rules

- Never invent a street address, building geometry, business ownership, or exact placement.
- Distinguish verified exact geometry from approximate placement in both UI and stored metadata.
- Respect data-provider licenses and attribution.
- Suppress or generalize sensitive/private locations when required.
- Do not expose owner dashboards, agent workspaces, treasury data, customer records, or private business settings in public world feeds.
- Businesses can manage only storefronts they have been authorized to claim.

## Delivery status

| Capability | Status |
|---|---|
| Address-label renderer in existing VR client | Implemented in code; not yet populated |
| Empty building feed contract | Implemented |
| Real-world geocoder and address provider | Not connected |
| Global road/building dataset | Not connected |
| Geographic-to-world coordinate service | Not connected |
| Global streamed world tiles | Not implemented |
| Business building claims and verification | Planned |
| Web/VR shared map and storefront records | Planned |
| Production deployment and Quest verification | Not verified |

No global import, production deployment, paid data subscription, or revenue is claimed by this increment.
