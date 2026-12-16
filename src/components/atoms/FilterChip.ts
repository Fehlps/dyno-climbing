import { renderIcon, type LucideIconName } from '../icons';

export interface FilterChipProps {
  label?: string;
  active?: boolean;
  size?: 'sm' | 'md';
  showIcon?: boolean;
  icon?: LucideIconName;
}

export function createFilterChip({
  label = 'Sapatilhas',
  active = false,
  size = 'md',
  showIcon = false,
  icon = 'SlidersHorizontal',
}: FilterChipProps = {}): string {
  const cls = active
    ? 'bg-dyno-amber text-dyno-ink'
    : 'bg-dyno-surface text-dyno-primary border border-white/10 hover:bg-dyno-surface2';
  const sz = size === 'sm' ? 'h-9 px-4 text-sm' : 'h-11 px-5 text-[15px]';
  return `
    <button
      type="button"
      aria-pressed="${active}"
      class="inline-flex items-center justify-center gap-2 rounded-full font-semibold transition-all duration-150 focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-dyno-amber ${cls} ${sz}"
    >
      ${showIcon ? renderIcon(icon, 16) : ''}
      <span>${label}</span>
    </button>
  `;
}
