import { renderIcon, type LucideIconName } from './icons';
import { createButton } from './atoms/Button';

export function createTextInput({
  label = 'Rótulo',
  showLabel = true,
  placeholder = 'nome@exemplo.com',
  helper = 'Texto de apoio',
  state = 'default' as 'default' | 'focus' | 'error' | 'disabled',
  showIcon = true,
  icon = 'Search' as LucideIconName,
} = {}): string {
  const border =
    state === 'focus'
      ? 'border-2 border-[#FCC44B] ring-2 ring-[#FCC44B]/30'
      : state === 'error'
      ? 'border border-[#DC2626]'
      : 'border border-[#D4D4D8] focus-within:border-[#FCC44B]';
  const bg = state === 'disabled' ? 'bg-[#F4F4F5] opacity-60' : 'bg-white';
  const helpColor = state === 'error' ? 'text-[#DC2626]' : 'text-[#71717A]';

  return `
    <div class="flex flex-col gap-1.5 w-full max-w-[300px] text-left">
      ${showLabel ? `<label class="text-[13px] font-medium text-[#18181B]">${label}</label>` : ''}
      <div class="flex items-center gap-2 h-10 px-3 rounded-lg transition-all ${bg} ${border}">
        ${showIcon ? `<span class="text-[#71717A]">${renderIcon(icon, 16)}</span>` : ''}
        <input type="text" placeholder="${placeholder}" ${state === 'disabled' ? 'disabled' : ''} aria-invalid="${state === 'error'}" class="w-full bg-transparent text-sm text-[#18181B] placeholder:text-[#71717A] focus:outline-none" />
      </div>
      <span class="text-xs ${helpColor}">${state === 'error' ? 'Verifique o campo informado' : helper}</span>
    </div>
  `;
}

export function createDSBadge(label = 'Marca', tone: 'neutral' | 'brand' | 'dark' | 'success' | 'error' | 'info' = 'brand', showIcon = false): string {
  const map = {
    neutral: 'bg-[#F4F4F5] text-[#18181B] border border-[#E4E4E7]',
    brand: 'bg-[#FCC44B] text-[#18181B]',
    dark: 'bg-[#242424] text-white',
    success: 'bg-[#DCFCE7] text-[#14532D] border border-[#BBF7D0]',
    error: 'bg-[#FEE2E2] text-[#991B1B] border border-[#FECACA]',
    info: 'bg-[#DBEAFE] text-[#1E40AF] border border-[#BFDBFE]',
  };
  return `<span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-semibold ${map[tone]}">${showIcon ? renderIcon('Check', 12) : ''}${label}</span>`;
}

export function createDSAlert(
  tone: 'success' | 'warning' | 'error' | 'info' = 'info',
  title = 'Troca grátis indoor',
  description = 'Provou apenas no ginásio? Primeira troca de tamanho sem custo.'
): string {
  const cfg = {
    success: { box: 'bg-[#F0FDF4] border-[#16A34A]/40 text-[#14532D]', ic: 'Check' as LucideIconName, icColor: 'text-[#16A34A]' },
    warning: { box: 'bg-[#FFFBEB] border-[#CA8A04]/40 text-[#713F12]', ic: 'Sparkles' as LucideIconName, icColor: 'text-[#CA8A04]' },
    error: { box: 'bg-[#FEF2F2] border-[#DC2626]/40 text-[#991B1B]', ic: 'X' as LucideIconName, icColor: 'text-[#DC2626]' },
    info: { box: 'bg-[#EFF6FF] border-[#2563EB]/40 text-[#1E3A8A]', ic: 'ShieldCheck' as LucideIconName, icColor: 'text-[#2563EB]' },
  }[tone];
  return `
    <div role="status" class="flex items-start gap-3 p-4 rounded-[10px] border max-w-[420px] text-left ${cfg.box}">
      <span class="mt-0.5 ${cfg.icColor}">${renderIcon(cfg.ic, 18)}</span>
      <div class="flex flex-col gap-1">
        <strong class="text-sm font-semibold">${title}</strong>
        <p class="text-[13px] leading-snug">${description}</p>
      </div>
    </div>
  `;
}

export function createTechSpectrum(label = 'Rigidez', level = 4, valueText = '4/5 · Alta'): string {
  return `
    <div class="flex flex-col gap-1.5 w-full max-w-[260px] text-left">
      <div class="flex items-center justify-between text-xs">
        <span class="font-semibold text-[#18181B]">${label}</span>
        <span class="font-medium text-[#52525B]">${valueText}</span>
      </div>
      <div class="grid grid-cols-5 gap-1">
        ${[1, 2, 3, 4, 5].map(i => `<span class="h-1.5 rounded-full ${i <= level ? 'bg-[#FCC44B]' : 'bg-[#E4E4E7]'}"></span>`).join('')}
      </div>
    </div>
  `;
}

export function createCleanBottomSheet(): string {
  return `
    <div role="dialog" aria-label="Guia de numeração" class="bg-white border border-[#E4E4E7] shadow-xl rounded-t-[20px] p-5 pt-3 w-full max-w-[360px] flex flex-col gap-4 text-left">
      <div class="w-10 h-1 rounded-full bg-[#D4D4D8] mx-auto"></div>
      <div class="flex items-center justify-between">
        <h3 class="text-lg font-bold text-[#18181B]">Guia de numeração (BR/EU)</h3>
        <button type="button" aria-label="Fechar" class="p-1.5 rounded-lg text-[#52525B] hover:bg-[#F4F4F5]">${renderIcon('X', 18)}</button>
      </div>
      <p class="text-sm text-[#52525B] leading-relaxed">Substitui modais flutuantes em 360px e 768px para alcance confortável com o polegar — sólido e limpo, sem gradiente.</p>
      ${createButton({ label: 'Confirmar tamanho 40 BR', variant: 'primary', size: 'md', fullWidth: true })}
    </div>
  `;
}
