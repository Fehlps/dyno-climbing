import type { Meta, StoryObj } from '@storybook/html';
import { createCleanBottomSheet } from '../components/ds-components';
import { createButton } from '../components/atoms/Button';

const meta: Meta = {
  title: '02 · Componentes/Superfícies, Modal & Bottom Sheet',
  parameters: { layout: 'padded' },
};
export default meta;

export const CardModalEBottomSheetLimpos: StoryObj = {
  render: () => `
    <div class="flex flex-wrap items-start gap-8">
      <article class="bg-white border border-[#E4E4E7] rounded-xl p-5 w-[300px] shadow-sm flex flex-col gap-4 text-left">
        <div class="h-40 rounded-lg bg-[#F4F4F5] dyno-pattern-holds"></div>
        <div class="flex flex-col gap-1">
          <h3 class="text-lg font-semibold text-[#18181B]">DYNO APEX Pro</h3>
          <p class="text-sm text-[#52525B]">Precisão em micro-regletes e heel hook estável.</p>
        </div>
        <div class="flex items-center gap-2">
          ${createButton({ label: 'Ver em 3D', variant: 'primary', size: 'sm' })}
          ${createButton({ label: 'Detalhes', variant: 'outline', size: 'sm' })}
        </div>
      </article>
      ${createCleanBottomSheet()}
    </div>
  `,
};
