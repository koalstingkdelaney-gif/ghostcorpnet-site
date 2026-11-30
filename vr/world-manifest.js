// GhostCorp world directory contract. Client metadata is for navigation only;
// private authorization must always be enforced by the backend as well.
export const WORLD_MANIFEST = Object.freeze({
  schemaVersion: 1,
  worldId: "ghostcorpnet",
  destinations: Object.freeze({
    atrium: Object.freeze({ title: "Central Atrium", access: "public", status: "available" }),
    command: Object.freeze({ title: "Command Center", access: "owner", status: "locked", requiresOwnerSession: true }),
    research: Object.freeze({ title: "Innovation Lab", access: "public", status: "available" }),
    games: Object.freeze({ title: "Game District", access: "public", status: "available" }),
    hangar: Object.freeze({ title: "Flight Hangar", access: "public", status: "available" }),
    city: Object.freeze({ title: "Skybridge", access: "public", status: "available" }),
    dream: Object.freeze({ title: "Dream Realm", access: "public", status: "preview" }),
    brands: Object.freeze({ title: "Brand District", access: "public", status: "available" }),
    fleet: Object.freeze({ title: "Fleet Deck", access: "public", status: "available" }),
    genesis: Object.freeze({ title: "GhostCorp City — Genesis", access: "public", status: "available" }),
    grid: Object.freeze({ title: "The Grid", access: "public", status: "available" }),
    marketplace: Object.freeze({ title: "Marketplace", access: "public", status: "available" }),
    frontier: Object.freeze({ title: "The Frontier", access: "public", status: "preview" })
  })
});

export function canVisitDestination(key, ownerSession = false) {
  const destination = WORLD_MANIFEST.destinations[key];
  if (!destination) return false;
  if (destination.access === "owner") return ownerSession && destination.status === "available";
  return destination.access === "public" &&
    (destination.status === "available" || destination.status === "preview");
}
