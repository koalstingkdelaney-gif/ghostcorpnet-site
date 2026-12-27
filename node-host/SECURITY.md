# Node host security requirements

- Never request administrator/root privileges for routine operation.
- Never execute downloaded code or arbitrary remote commands.
- Accept only signed, versioned task definitions from an authenticated coordinator.
- Enforce CPU, memory, disk, network, and runtime quotas locally.
- Use short-lived, revocable node credentials; never ask hosts for personal account passwords or SSH keys.
- Keep task workspaces isolated and delete them after completion according to a published retention policy.
- Provide visible pause/stop/uninstall controls and a local activity log.
- Fail closed when coordinator identity, signatures, policy, or quotas cannot be verified.
- Publish source, release hashes, supported platforms, permissions, and incident contact before inviting public hosts.
