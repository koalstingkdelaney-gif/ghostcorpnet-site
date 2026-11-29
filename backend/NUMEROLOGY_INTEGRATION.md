# GhostCorp corporate numerology integration

Status: implemented API module; client/Jarvis presentation remains a follow-up integration.

## Profile
- Business name: GhostCorp
- Planned founding date: 2027-01-14 (a future planning date, not a claim of legal formation)
- Pythagorean name number: 4
- Founding-date number: 8
- Founding day: 14/5
- Founding year: 11/2

## API
- `GET /api/v1/numerology/profile`
- `GET /api/v1/numerology/guidance?date=YYYY-MM-DD`

Both endpoints require the backend service bearer token. Never place that token in Quest/browser JavaScript. Expose the data to browser clients only through the authenticated same-origin owner gateway.

## Daily themes
1 leadership/beginnings; 2 cooperation; 3 creation/communication; 4 foundations/reliability; 5 experimentation/expansion; 6 service/responsibility; 7 research; 8 commercial/financial review; 9 completion/reflection.

## Non-negotiable decision hierarchy
1. Safety, law, security, incident response, and customer obligations.
2. Verified financial evidence and available resources.
3. Business goals, deadlines, and operational priorities.
4. Numerology as optional reflection only.

There are no numerologically "bad" days. Never shut down essential services, reject an evidenced profitable opportunity, miss a deadline, spend money, transfer funds, or make a hiring/legal decision solely because of numerology. Track outcomes separately before making any claim that themes predict performance.

Personal birth details are intentionally not committed to this public repository.
