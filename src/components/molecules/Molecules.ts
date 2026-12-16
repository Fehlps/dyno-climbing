import { createButton } from '../atoms/Button';
import { createBadge } from '../atoms/Badge';
import { createIconButton } from '../atoms/IconButton';
import { renderIcon } from '../icons';

export interface ProductCardProps {
  name?: string;
  category?: string;
  benefit?: string;
  price?: string;
  rating?: string;
  rankLabel?: string;
  featured?: boolean;
}

export function createProductCard({
  name = 'DYNO APEX Pro',
  category = 'SAPATILHA · BOULDER',
  benefit = 'Precisão em micro-regletes e heel hook estável.',
  price = 'R$ 749',
  rating = '4.9 (128)',
  rankLabel = '#1 Mais Vendido',
  featured = false,
}: ProductCardProps = {}): string {
  const border = featured ? 'border-dyno-amber' : 'border-white/10 hover:border-white/20';
  return `
    <article class="flex flex-col gap-4 p-5 rounded-lg bg-dyno-surface border ${border} w-full max-w-[320px] text-left transition-transform duration-200 hover:-translate-y-1">
      <div class="relative flex items-start justify-between p-3 h-[200px] rounded-md bg-dyno-deep dyno-pattern-volumes">
        ${createBadge({ label: rankLabel, variant: 'amber', size: 'sm', showIcon: true, icon: 'Sparkles' })}
        ${createBadge({ label: '3D', variant: 'glass', size: 'sm', showIcon: true, icon: 'Box' })}
      </div>
      <div class="flex flex-col gap-2">
        <span class="text-xs font-semibold tracking-[0.08em] text-dyno-amber">${category}</span>
        <h3 class="text-xl font-semibold tracking-[-0.015em] text-dyno-primary leading-tight">${name}</h3>
        <p class="text-sm text-dyno-secondary leading-relaxed">${benefit}</p>
        <div class="flex items-center gap-1.5 text-[13px] font-medium text-dyno-secondary pt-1">
          <span class="text-dyno-amber">${renderIcon('Star', 14)}</span>
          <span>${rating}</span>
        </div>
      </div>
      <div class="flex items-center justify-between gap-3 pt-2">
        <span class="text-[22px] font-bold text-dyno-primary">${price}</span>
        ${createButton({ label: 'Ver em 3D', variant: 'primary', size: 'md', showLeftIcon: false, showRightIcon: true, rightIcon: 'ArrowRight' })}
      </div>
    </article>
  `;
}

export function createQuantityStepper(quantity = 1): string {
  return `
    <div class="inline-flex items-center gap-3 p-1 rounded-full bg-dyno-deep border border-white/10">
      ${createIconButton({ ariaLabel: 'Diminuir quantidade', style: 'surface', size: 'sm', icon: 'Minus' })}
      <span class="min-w-[24px] text-center text-base font-semibold text-dyno-primary">${quantity}</span>
      ${createIconButton({ ariaLabel: 'Aumentar quantidade', style: 'surface', size: 'sm', icon: 'Plus' })}
    </div>
  `;
}

export function createSizePill(size = '40', state: 'default' | 'selected' | 'unavailable' = 'default'): string {
  const cls =
    state === 'selected'
      ? 'bg-dyno-amber text-dyno-ink'
      : state === 'unavailable'
      ? 'bg-dyno-deep text-dyno-muted border border-white/10 opacity-45 line-through cursor-not-allowed'
      : 'bg-dyno-surface text-dyno-primary border border-white/10 hover:border-dyno-amber/60';
  return `
    <button
      type="button"
      ${state === 'unavailable' ? 'disabled' : ''}
      aria-pressed="${state === 'selected'}"
      class="inline-flex items-center justify-center w-[52px] h-12 rounded-md text-[15px] font-semibold transition-all focus-visible:outline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-dyno-amber ${cls}"
    >${size}</button>
  `;
}

export function createSpecAccordion(
  title = 'Especificações técnicas',
  content = 'Sola: 3.5mm alta aderência (Shore A 72) · Peso: 215g (par 40 BR) · Cabedal: Microfibra respirável · Perfil: Agressivo moderado.',
  expanded = false
): string {
  return `
    <details ${expanded ? 'open' : ''} class="w-full max-w-[540px] rounded-md bg-dyno-surface border border-white/10 open:border-dyno-amber/60 px-6 py-5 text-left transition-colors">
      <summary class="flex items-center justify-between cursor-pointer list-none text-base font-semibold text-dyno-primary">
        <span>${title}</span>
        <span class="text-dyno-amber">${renderIcon('ChevronDown', 20)}</span>
      </summary>
      <p class="pt-3 text-sm leading-relaxed text-dyno-secondary">${content}</p>
    </details>
  `;
}
