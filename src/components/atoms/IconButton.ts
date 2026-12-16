import { renderIcon, type LucideIconName } from '../icons';

export interface IconButtonProps {
  ariaLabel?: string;
  style?: 'primary' | 'glass' | 'surface';
  size?: 'sm' | 'md' | 'lg';
  icon?: LucideIconName;
}

export function createIconButton({
  ariaLabel = 'Avançar',
  style = 'glass',
  size = 'md',
  icon = 'ArrowRight',
}: IconButtonProps = {}): string {
  const stCls =
    style === 'primary'
      ? 'bg-dyno-amber text-dyno-ink hover:bg-dyno-amberHover'
      : style === 'glass'
      ? 'dyno-glass-surface text-dyno-primary hover:border-white/20'
      : 'bg-dyno-surface text-dyno-primary border border-white/10 hover:bg-dyno-surface2';
  const szMap = { sm: { cls: 'w-9 h-9', ic: 16 }, md: { cls: 'w-11 h-11', ic: 20 }, lg: { cls: 'w-[52px] h-[52px]', ic: 22 } }[size];

  return `
    <button
      type="button"
      aria-label="${ariaLabel}"
      class="inline-flex items-center justify-center rounded-full transition-all duration-150 active:scale-95 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-dyno-amber ${stCls} ${szMap.cls}"
    >
      ${renderIcon(icon, szMap.ic)}
    </button>
  `;
}
