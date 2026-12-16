import { renderIcon, type LucideIconName } from '../icons';

export type ButtonVariant = 'primary' | 'secondary' | 'outline' | 'ghost' | 'destructive' | 'link';
export type ButtonSize = 'sm' | 'md' | 'lg';
export type ButtonState = 'default' | 'hover' | 'pressed' | 'focus' | 'disabled' | 'loading';

export interface ButtonProps {
  label?: string;
  showLabel?: boolean;
  variant?: ButtonVariant;
  size?: ButtonSize;
  state?: ButtonState;
  showLeftIcon?: boolean;
  leftIcon?: LucideIconName;
  showRightIcon?: boolean;
  rightIcon?: LucideIconName;
  fullWidth?: boolean;
}

const SIZE_MAP: Record<ButtonSize, { cls: string; ic: number }> = {
  sm: { cls: 'h-8 px-3 text-[13px] gap-2', ic: 14 },
  md: { cls: 'h-10 px-4 text-sm gap-2', ic: 16 },
  lg: { cls: 'h-12 px-6 text-[15px] gap-2', ic: 18 },
};

function getVariantClasses(variant: ButtonVariant, state: ButtonState): string {
  const focusCls = state === 'focus' ? 'ring-2 ring-offset-2 ring-[#FCC44B]' : '';
  const disabledCls = state === 'disabled' ? 'opacity-50 pointer-events-none' : '';

  const base: Record<ButtonVariant, Record<'default' | 'hover' | 'pressed', string>> = {
    primary: {
      default: 'bg-[#FCC44B] text-[#18181B] hover:bg-[#FFD270] active:bg-[#E5AC32]',
      hover: 'bg-[#FFD270] text-[#18181B]',
      pressed: 'bg-[#E5AC32] text-[#18181B]',
    },
    secondary: {
      default: 'bg-[#242424] text-white hover:bg-[#323236] active:bg-[#18181B]',
      hover: 'bg-[#323236] text-white',
      pressed: 'bg-[#18181B] text-white',
    },
    outline: {
      default: 'bg-white text-[#18181B] border border-[#D4D4D8] hover:bg-[#F4F4F5] active:bg-[#E4E4E7]',
      hover: 'bg-[#F4F4F5] text-[#18181B] border border-[#D4D4D8]',
      pressed: 'bg-[#E4E4E7] text-[#18181B] border border-[#D4D4D8]',
    },
    ghost: {
      default: 'bg-transparent text-[#18181B] hover:bg-[#F4F4F5] active:bg-[#E4E4E7]',
      hover: 'bg-[#F4F4F5] text-[#18181B]',
      pressed: 'bg-[#E4E4E7] text-[#18181B]',
    },
    destructive: {
      default: 'bg-[#DC2626] text-white hover:bg-[#B91C1C] active:bg-[#991B1B]',
      hover: 'bg-[#B91C1C] text-white',
      pressed: 'bg-[#991B1B] text-white',
    },
    link: {
      default: 'bg-transparent text-[#242424] hover:underline underline-offset-4 !px-1',
      hover: 'bg-transparent text-[#18181B] underline underline-offset-4 !px-1',
      pressed: 'bg-transparent text-[#0D0D0F] underline underline-offset-4 !px-1',
    },
  };

  const stateKey = state === 'hover' || state === 'pressed' ? state : 'default';
  return `${base[variant][stateKey]} ${focusCls} ${disabledCls}`;
}

export function createButton({
  label = 'Botão',
  showLabel = true,
  variant = 'primary',
  size = 'md',
  state = 'default',
  showLeftIcon = false,
  leftIcon = 'Plus',
  showRightIcon = false,
  rightIcon = 'ArrowRight',
  fullWidth = false,
}: ButtonProps = {}): string {
  const sz = SIZE_MAP[size];
  const widthCls = fullWidth ? 'w-full' : 'inline-flex';
  const variantCls = getVariantClasses(variant, state);

  const inner =
    state === 'loading'
      ? `<svg width="${sz.ic}" height="${sz.ic}" viewBox="0 0 24 24" fill="none" class="animate-spin shrink-0" aria-hidden="true"><circle cx="12" cy="12" r="9" stroke="currentColor" stroke-opacity="0.25" stroke-width="2.5"/><path d="M21 12a9 9 0 0 0-9-9" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"/></svg><span>Carregando...</span>`
      : `
        ${showLeftIcon ? renderIcon(leftIcon, sz.ic) : ''}
        ${showLabel ? `<span>${label}</span>` : ''}
        ${showRightIcon ? renderIcon(rightIcon, sz.ic) : ''}
      `;

  return `
    <button
      type="button"
      ${state === 'disabled' || state === 'loading' ? 'disabled' : ''}
      aria-busy="${state === 'loading'}"
      class="${widthCls} items-center justify-center rounded-lg font-semibold leading-none transition-colors duration-150 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 focus-visible:ring-[#FCC44B] ${sz.cls} ${variantCls}"
    >${inner}</button>
  `;
}
