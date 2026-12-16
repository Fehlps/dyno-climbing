import { createButton } from '../atoms/Button';
import { createBadge } from '../atoms/Badge';
import { createIconButton } from '../atoms/IconButton';
import { createQuantityStepper, createSizePill } from '../molecules/Molecules';
import { renderIcon } from '../icons';

export function createNavbar(breakpoint: 'desktop' | 'tablet' | 'mobile' = 'desktop'): string {
  const widthCls = breakpoint === 'mobile' ? 'max-w-[360px] px-4' : breakpoint === 'tablet' ? 'max-w-[768px] px-8' : 'w-full max-w-[1440px] px-12';
  return `
    <header class="dyno-glass-surface rounded-lg h-[72px] flex items-center justify-between ${widthCls}">
      <a href="#" class="dyno-wordmark text-dyno-primary ${breakpoint === 'mobile' ? 'text-[22px]' : 'text-[26px]'}">DYNO</a>
      ${breakpoint === 'desktop' ? `
        <nav aria-label="Navegação principal" class="flex items-center gap-8 text-[15px] font-medium text-dyno-secondary">
          <a href="#" class="hover:text-dyno-primary transition-colors">Coleções</a>
          <a href="#" class="hover:text-dyno-primary transition-colors">Sapatilhas</a>
          <a href="#" class="hover:text-dyno-primary transition-colors">Hangboards</a>
          <a href="#" class="hover:text-dyno-primary transition-colors">Fingerboards</a>
          <a href="#" class="hover:text-dyno-primary transition-colors">Sobre</a>
        </nav>
      ` : ''}
      <div class="flex items-center gap-3">
        ${breakpoint !== 'mobile' ? createIconButton({ ariaLabel: 'Buscar produtos', style: 'glass', size: 'md', icon: 'Search' }) : ''}
        ${createIconButton({ ariaLabel: 'Abrir carrinho', style: 'glass', size: 'md', icon: 'ShoppingBag' })}
        ${breakpoint !== 'desktop' ? createIconButton({ ariaLabel: 'Abrir menu', style: 'glass', size: 'md', icon: 'Menu' }) : ''}
      </div>
    </header>
  `;
}

export function createProductBuyBox(): string {
  return `
    <aside class="flex flex-col gap-5 p-8 rounded-xl bg-dyno-surface border border-white/10 w-full max-w-[460px] text-left">
      <div>${createBadge({ label: 'Em estoque · Envio imediato', variant: 'success', size: 'sm', showIcon: true, icon: 'Check' })}</div>
      <div class="flex flex-col gap-2">
        <h2 class="text-[28px] font-bold tracking-[-0.015em] text-dyno-primary leading-tight">DYNO APEX Pro</h2>
        <p class="text-[15px] text-dyno-secondary leading-relaxed">Precisão em micro-regletes e heel hook estável para boulder e competição.</p>
        <div class="flex items-center gap-1.5 text-sm font-medium text-dyno-secondary">
          <span class="text-dyno-amber">${renderIcon('Star', 16)}</span>
          <span>4.9 · 128 avaliações verificadas</span>
        </div>
      </div>
      <div class="flex flex-col gap-1">
        <span class="text-4xl font-bold text-dyno-primary">R$ 749,00</span>
        <span class="text-sm text-dyno-muted">ou 6x de R$ 124,83 sem juros · Pix 5% off</span>
      </div>
      <div class="flex flex-col gap-3">
        <div class="flex items-center justify-between">
          <span class="text-sm font-semibold text-dyno-primary">Tamanho (BR)</span>
          <button type="button" class="inline-flex items-center gap-1.5 text-[13px] font-semibold text-dyno-amber hover:underline">
            ${renderIcon('Ruler', 14)}
            <span>Guia BR / EU / US</span>
          </button>
        </div>
        <div class="flex flex-wrap gap-2">
          ${createSizePill('38', 'default')}
          ${createSizePill('39', 'default')}
          ${createSizePill('40', 'selected')}
          ${createSizePill('41', 'default')}
          ${createSizePill('42', 'unavailable')}
        </div>
      </div>
      <div class="flex flex-col gap-3 pt-1">
        ${createButton({ label: 'Adicionar ao carrinho', variant: 'primary', size: 'lg', showLeftIcon: true, leftIcon: 'ShoppingBag', showRightIcon: false, fullWidth: true })}
        ${createButton({ label: 'Comprar agora', variant: 'secondary', size: 'lg', showLeftIcon: false, showRightIcon: true, rightIcon: 'ArrowRight', fullWidth: true })}
      </div>
      <div class="flex items-center gap-5 pt-1 text-[13px] font-medium text-dyno-muted">
        <span class="inline-flex items-center gap-1.5">${renderIcon('Truck', 16)} Frete grátis Brasil</span>
        <span class="inline-flex items-center gap-1.5">${renderIcon('ShieldCheck', 16)} Garantia 12 meses</span>
      </div>
    </aside>
  `;
}

export function createMobileBottomSheet(): string {
  return `
    <div role="dialog" aria-label="Seu Carrinho" class="dyno-glass-surface rounded-t-xl rounded-b-none p-5 pt-3 w-full max-w-[360px] flex flex-col gap-5 text-left">
      <div class="w-11 h-1 rounded-full bg-white/25 mx-auto"></div>
      <div class="flex items-center justify-between">
        <h3 class="text-xl font-bold text-dyno-primary">Seu Carrinho (1)</h3>
        ${createIconButton({ ariaLabel: 'Fechar carrinho', style: 'glass', size: 'md', icon: 'X' })}
      </div>
      <div class="flex items-center justify-between gap-3 p-3 rounded-md bg-dyno-surface border border-white/10">
        <div class="flex flex-col gap-1">
          <span class="text-[15px] font-semibold text-dyno-primary">DYNO APEX Pro · 40 BR</span>
          <span class="text-[15px] font-bold text-dyno-amber">R$ 749,00</span>
        </div>
        ${createQuantityStepper(1)}
      </div>
      ${createButton({ label: 'Finalizar compra', variant: 'primary', size: 'lg', showLeftIcon: false, showRightIcon: true, rightIcon: 'ArrowRight', fullWidth: true })}
    </div>
  `;
}
