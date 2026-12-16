import { renderIcon, type LucideIconName } from '../icons';

export type BadgeVariant = 'amber' | 'glass' | 'success' | 'error' | 'neutral';
export type BadgeSize = 'sm' | 'md';

export interface BadgeProps {
  label?: string;
  variant?: BadgeVariant;
  size?: BadgeSize;
  showIcon?: boolean;
  icon?: LucideIconName;
}

const VARIANT_CLS: Record<BadgeVariant, string> = {
  amber: 'bg-dyno-amber text-dyno-ink',
  glass: 'dyno-glass-surface text-dyno-primary',
  success: 'bg-dyno-deep text-dyno-success border border-dyno-success/50',
  error: 'bg-dyno-deep text-dyno-error border border-dyno-error/50',
  neutral: 'bg-dyno-surface text-dyno-secondary border border-white/10',
};

export function createBadge({
  label = 'Mais Vendido',
  variant = 'amber',
  size = 'md',
  showIcon = true,
  icon = 'Sparkles',
}: BadgeProps = {}): string {
  const szCls = size === 'sm' ? 'h-6 px-2.5 text-xs gap-1.5' : 'h-8 px-3 text-[13px] gap-1.5';
  const icoSz = size === 'sm' ? 12 : 14;
  return `
    <span class="inline-flex items-center rounded-full font-semibold leading-none ${VARIANT_CLS[variant]} ${szCls}">
      ${showIcon ? renderIcon(icon, icoSz) : ''}
      <span>${label}</span>
    </span>
  `;
}
