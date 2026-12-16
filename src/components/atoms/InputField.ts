import { renderIcon, type LucideIconName } from '../icons';

export type InputState = 'default' | 'focus' | 'error' | 'disabled';

export interface InputFieldProps {
  label?: string;
  value?: string;
  placeholder?: string;
  helper?: string;
  showHelper?: boolean;
  state?: InputState;
  showLeftIcon?: boolean;
  leftIcon?: LucideIconName;
  showRightIcon?: boolean;
  rightIcon?: LucideIconName;
}

export function createInputField({
  label = 'CEP de entrega',
  value = '01310-100',
  placeholder = 'Digite seu CEP',
  helper = 'Frete grátis acima de R$ 399.',
  showHelper = true,
  state = 'default',
  showLeftIcon = true,
  leftIcon = 'Search',
  showRightIcon = false,
  rightIcon = 'Check',
}: InputFieldProps = {}): string {
  const borderCls =
    state === 'focus'
      ? 'border-2 border-dyno-amber ring-2 ring-dyno-amber/30'
      : state === 'error'
      ? 'border border-dyno-error'
      : 'border border-white/10 focus-within:border-dyno-amber';
  const helperColor = state === 'error' ? 'text-dyno-error' : 'text-dyno-muted';
  const disabledCls = state === 'disabled' ? 'opacity-50 pointer-events-none' : '';

  return `
    <div class="flex flex-col gap-2 w-full max-w-[360px] text-left ${disabledCls}">
      <label class="text-sm font-medium text-dyno-secondary">${label}</label>
      <div class="flex items-center gap-3 h-12 px-4 rounded-md bg-dyno-surface transition-all ${borderCls}">
        ${showLeftIcon ? `<span class="text-dyno-muted">${renderIcon(leftIcon, 18)}</span>` : ''}
        <input
          type="text"
          value="${value}"
          placeholder="${placeholder}"
          ${state === 'disabled' ? 'disabled' : ''}
          aria-invalid="${state === 'error'}"
          class="w-full bg-transparent text-base text-dyno-primary placeholder:text-dyno-muted focus:outline-none"
        />
        ${showRightIcon ? `<span class="${state === 'error' ? 'text-dyno-error' : 'text-dyno-success'}">${renderIcon(rightIcon, 18)}</span>` : ''}
      </div>
      ${showHelper ? `<span class="text-[13px] ${helperColor}">${state === 'error' ? 'Informe um CEP válido com 8 dígitos.' : helper}</span>` : ''}
    </div>
  `;
}
