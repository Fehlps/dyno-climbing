import type { Preview } from '@storybook/html';
import '../src/styles/main.css';

const preview: Preview = {
  parameters: {
    backgrounds: {
      default: 'DYNO Claro (#FFFFFF)',
      values: [
        { name: 'DYNO Claro (#FFFFFF)', value: '#FFFFFF' },
        { name: 'DYNO Surface (#FAFAFA)', value: '#FAFAFA' },
        { name: 'DYNO Grafite (#242424)', value: '#242424' },
        { name: 'DYNO Ônix (#18181B)', value: '#18181B' },
      ],
    },
    viewport: {
      viewports: {
        dynoDesktop: { name: 'DYNO Desktop (1920px)', styles: { width: '1920px', height: '1080px' } },
        dynoTablet: { name: 'DYNO Tablet (768px)', styles: { width: '768px', height: '1024px' } },
        dynoMobile: { name: 'DYNO Mobile (360px)', styles: { width: '360px', height: '800px' } },
      },
    },
    a11y: {
      config: { rules: [{ id: 'color-contrast', enabled: true }] },
    },
  },
};

export default preview;
