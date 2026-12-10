import react from '@vitejs/plugin-react';
import path from 'path';
import {defineConfig} from 'vite';

export default defineConfig(() => ({
  // The embedded bundle may be hosted below different mirror paths.
  // Resolve emitted CSS, fonts and images relative to the bundle itself.
  base: './',
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, '.'),
    },
  },
  build: {
    // Chrome 92 is the oldest confirmed target device in the mirror tests.
    // Keep JS and CSS output within that browser's supported syntax/features.
    target: 'chrome92',
    cssTarget: 'chrome92',
  },
  server: {
    hmr: process.env.DISABLE_HMR !== 'true',
    watch: process.env.DISABLE_HMR === 'true' ? null : {},
  },
}));