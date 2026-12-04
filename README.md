# GhostCorpNet

GhostCorpNet is the public website and the canonical source repository for the GhostCorp web and immersive workspace.

## GhostCorp VR

- **Live entry point:** https://ghostcorpnet.com/vr/
- **Source:** [vr/](./vr/)
- **Main experience:** [vr/index.html](./vr/index.html)
- **Project guide:** [vr/README.md](./vr/README.md)
- **Implementation roadmap:** [vr/IMPLEMENTATION_ROADMAP.md](./vr/IMPLEMENTATION_ROADMAP.md)
- **Architecture:** [SYSTEM_ARCHITECTURE.md](./SYSTEM_ARCHITECTURE.md)

The existing VR client is a browser-hosted WebXR/PWA experience intended for Meta Quest 3 Browser, with a desktop fallback. It is not a signed native Quest APK. A source file or successful static build does not prove production backend connectivity or physical-headset compatibility; see the VR guide and roadmap for verified, partial, planned, and blocked status.

## Development

Preserve the existing site and shared backend. Extend the current `vr/` project rather than creating a duplicate VR repository. Run the repository's VR smoke workflow when changing VR files. Production readiness requires browser and Quest testing, authenticated backend integration, and deployment health checks.
