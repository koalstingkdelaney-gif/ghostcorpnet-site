'use strict';

// Deliberately fail closed: the coordinator and signed enrollment protocol
// have not yet been implemented. This placeholder performs no networking,
// background work, file scanning, or device enrollment.

const configured = Boolean(process.env.GHOSTCORP_COORDINATOR_URL && process.env.GHOSTCORP_ENROLLMENT_TOKEN);
console.error('GhostCorp volunteer node is not operational yet.');
console.error('No workloads will run and no device data will be accessed.');
if (configured) {
  console.error('Coordinator settings detected, but this preview does not accept enrollment.');
}
console.error('See node-host/README.md for launch requirements and security status.');
process.exitCode = 2;
