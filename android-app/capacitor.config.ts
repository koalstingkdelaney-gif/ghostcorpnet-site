import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.ghostcorpnet.spectre',
  appName: 'GhostCorp',
  webDir: '../vr',
  bundledWebRuntime: false,
  android: {
    allowMixedContent: false,
    backgroundColor: '#070b14'
  }
};

export default config;
