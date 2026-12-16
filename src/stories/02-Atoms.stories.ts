import type { Meta, StoryObj } from '@storybook/html';
import { createButton, type ButtonProps, type ButtonVariant, type ButtonState } from '../components/atoms/Button';
import { LUCIDE_ICON_NAMES } from '../components/icons';

const meta: Meta<ButtonProps> = {
  title: '02 · Componentes/Botões (6 famílias × 6 estados)',
  parameters: { layout: 'padded' },
  argTypes: {
    label: { control: 'text' },
    showLabel: { control: 'boolean' },
    variant: { control: 'select', options: ['primary', 'secondary', 'outline', 'ghost', 'destructive', 'link'] },
    size: { control: 'select', options: ['sm', 'md', 'lg'] },
    state: { control: 'select', options: ['default', 'hover', 'pressed', 'focus', 'disabled', 'loading'] },
    showLeftIcon: { control: 'boolean' },
    leftIcon: { control: 'select', options: LUCIDE_ICON_NAMES },
    showRightIcon: { control: 'boolean' },
    rightIcon: { control: 'select', options: LUCIDE_ICON_NAMES },
  },
  args: {
    label: 'Explorar coleção',
    showLabel: true,
    variant: 'primary',
    size: 'md',
    state: 'default',
    showLeftIcon: false,
    leftIcon: 'ShoppingBag',
    showRightIcon: true,
    rightIcon: 'ArrowRight',
  },
  render: (args) => createButton(args),
};
export default meta;

export const Playground: StoryObj<ButtonProps> = {};

const VARIANTS: [ButtonVariant, string][] = [
  ['primary', 'Botão primário (#FCC44B)'],
  ['secondary', 'Botão secundário (#242424)'],
  ['outline', 'Botão contorno'],
  ['ghost', 'Botão fantasma'],
  ['destructive', 'Botão destrutivo'],
  ['link', 'Botão link'],
];
const STATES: [ButtonState, string][] = [
  ['default', 'Padrão'],
  ['hover', 'Hover'],
  ['pressed', 'Pressionado'],
  ['focus', 'Foco'],
  ['disabled', 'Desativado'],
  ['loading', 'Carregando'],
];

export const MatrizCompletaDeEstados: StoryObj = {
  render: () => `
    <div class="flex flex-col gap-8 text-left">
      ${VARIANTS.map(([v, title]) => `
        <div class="flex flex-col gap-3">
          <h3 class="text-sm font-semibold text-[#18181B]">${title}</h3>
          <div class="flex flex-wrap items-center gap-4 p-5 rounded-xl bg-[#F4F4F5]">
            ${STATES.map(([st, lbl]) => `
              <div class="flex flex-col items-start gap-1.5">
                <span class="text-[11px] font-medium text-[#71717A]">${lbl}</span>
                ${createButton({ label: 'Botão', variant: v, size: 'md', state: st })}
              </div>
            `).join('')}
          </div>
        </div>
      `).join('')}
    </div>
  `,
};
