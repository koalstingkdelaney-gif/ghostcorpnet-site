// GhostCorp real-world building address layer.
// Renders only verified, intentionally published building records supplied by
// the geospatial ingestion pipeline. Coordinates are GhostCorp-local meters;
// geographic coordinates must be transformed by a licensed-data adapter first.
export function attachWorldAddressLayer({ THREE, world, sourceUrl = "./world-buildings.json" }) {
  const root = new THREE.Group();
  root.name = "GhostCorp verified real-world buildings";
  world.add(root);
  const rendered = new Map();
  const maxBuildings = 500;

  function validRecord(record) {
    if (!record || typeof record !== "object") return false;
    if (typeof record.id !== "string" || !record.id.trim() || record.id.length > 120) return false;
    if (typeof record.address !== "string" || !record.address.trim() || record.address.length > 220) return false;
    if (record.publication_status !== "published" || record.verification_status !== "verified") return false;
    if (!Array.isArray(record.world_position) || record.world_position.length !== 3 ||
        record.world_position.some(v => !Number.isFinite(v) || Math.abs(v) > 100000)) return false;
    if (record.dimensions && (!Array.isArray(record.dimensions) || record.dimensions.length !== 3 ||
        record.dimensions.some(v => !Number.isFinite(v) || v < 2 || v > 500))) return false;
    if (typeof record.source !== "string" || !record.source.trim() || record.source.length > 160) return false;
    if (typeof record.license !== "string" || !record.license.trim() || record.license.length > 160) return false;
    return true;
  }

  function makeAddressSprite(record, height) {
    const canvas = document.createElement("canvas");
    canvas.width = 1024;
    canvas.height = 256;
    const ctx = canvas.getContext("2d");
    ctx.fillStyle = "rgba(4,15,27,.94)";
    ctx.fillRect(0, 0, canvas.width, canvas.height);
    ctx.strokeStyle = "#65eaff";
    ctx.lineWidth = 8;
    ctx.strokeRect(8, 8, canvas.width - 16, canvas.height - 16);
    ctx.fillStyle = "#65eaff";
    ctx.font = "700 30px system-ui";
    ctx.fillText("GHOSTCORP VERIFIED LOCATION", 34, 55);
    ctx.fillStyle = "#f4fbff";
    ctx.font = "700 58px system-ui";
    const address = record.address.trim();
    ctx.fillText(address.length > 34 ? address.slice(0, 31) + "…" : address, 34, 132);
    const locality = [record.locality, record.region, record.country].filter(Boolean).join(" · ");
    ctx.fillStyle = "#a8c5d8";
    ctx.font = "34px system-ui";
    ctx.fillText(locality.slice(0, 52) || "Address verified · building data licensed", 34, 194);
    const texture = new THREE.CanvasTexture(canvas);
    texture.colorSpace = THREE.SRGBColorSpace;
    const sprite = new THREE.Sprite(new THREE.SpriteMaterial({ map: texture, transparent: true, depthWrite: false }));
    sprite.scale.set(8.2, 2.05, 1);
    sprite.position.set(0, height / 2 + 2.6, 0);
    sprite.userData.addressRecordId = record.id;
    return sprite;
  }

  function clear() {
    for (const object of [...root.children]) {
      root.remove(object);
      object.traverse?.(child => {
        child.geometry?.dispose?.();
        if (Array.isArray(child.material)) child.material.forEach(m => m.dispose?.());
        else child.material?.dispose?.();
        child.material?.map?.dispose?.();
      });
    }
    rendered.clear();
  }

  function apply(payload) {
    if (!payload || payload.schema_version !== 1 || !Array.isArray(payload.buildings)) return;
    clear();
    for (const record of payload.buildings.slice(0, maxBuildings)) {
      if (!validRecord(record) || rendered.has(record.id)) continue;
      const [x, y, z] = record.world_position;
      const [width, height, depth] = record.dimensions || [12, 9, 12];
      const building = new THREE.Mesh(
        new THREE.BoxGeometry(width, height, depth),
        new THREE.MeshStandardMaterial({ color: 0x29485b, metalness: 0.42, roughness: 0.48 })
      );
      building.position.set(x, y + height / 2, z);
      building.name = "Verified building " + record.id;
      building.userData = { address: record.address, source: record.source, license: record.license };
      root.add(building);
      const label = makeAddressSprite(record, height);
      label.position.set(x, y + height + 2.6, z);
      root.add(label);
      rendered.set(record.id, { building, label });
    }
    window.dispatchEvent(new CustomEvent("ghostcorp:address-layer-updated", {
      detail: { rendered: rendered.size, source: payload.source || "static-world-building-feed" }
    }));
  }

  window.addEventListener("ghostcorp:world-buildings", event => apply(event.detail));
  fetch(sourceUrl, { cache: "no-store", headers: { Accept: "application/json" } })
    .then(response => response.ok ? response.json() : null)
    .then(apply)
    .catch(() => { /* Keep the existing VR scene available when the feed is offline. */ });

  return { root, apply, clear, get count() { return rendered.size; } };
}
