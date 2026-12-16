import './styles/site.css';
import { createButton, type ButtonVariant, type ButtonState } from './components/atoms/Button';
import { createTextInput, createDSBadge, createDSAlert, createTechSpectrum, createCleanBottomSheet } from './components/ds-components';

const root = document.getElementById('ds-page-root');
if (root) {
  const variants: [ButtonVariant, string][] = [
    ['primary', 'Primário'],
    ['secondary', 'Secundário'],
    ['outline', 'Contorno'],
    ['ghost', 'Fantasma'],
    ['destructive', 'Destrutivo'],
    ['link', 'Link'],
  ];
  const states: [ButtonState, string][] = [
    ['default', 'Padrão'],
    ['hover', 'Hover'],
    ['pressed', 'Pressionado'],
    ['focus', 'Foco'],
    ['disabled', 'Desativado'],
    ['loading', 'Carregando'],
  ];

  root.innerHTML = `
    <section class="p-8 tablet:p-12 rounded-2xl bg-[#18181B] text-white text-left flex flex-col gap-3">
      <span class="text-xs font-semibold tracking-[0.08em] text-[#FCC44B]">DESIGN SYSTEM INTERATIVO · v2.0</span>
      <h1 class="text-3xl tablet:text-5xl font-bold tracking-[-0.025em]">DYNO<span class="text-[#FCC44B]">.</span> — Organismo Vivo</h1>
      <p class="text-base text-[#D4D4D8] max-w-[680px]">Escala estrita de 4px, acessibilidade WCAG 2.1 AA+, equilíbrio Claro/Escuro, zero gradiente em componentes funcionais e 100% sincronizado com o Figma e o Storybook.</p>
    </section>

    <section class="flex flex-col gap-6 text-left">
      <h2 class="text-2xl font-bold">1. Paleta, Proporção 60/30/10 &amp; WCAG AA+</h2>
      <div class="flex h-24 rounded-xl overflow-hidden border border-[#E4E4E7]">
        <div class="w-[60%] bg-[#F4F4F5] p-3 flex items-end text-xs font-semibold text-[#52525B]">60% Neutros</div>
        <div class="w-[30%] bg-[#242424] p-3 flex items-end text-xs font-semibold text-white">30% Grafite #242424</div>
        <div class="w-[10%] bg-[#FCC44B] p-3 flex items-end text-xs font-semibold text-[#18181B]">10% Âmbar</div>
      </div>
    </section>

    <section class="flex flex-col gap-6 text-left">
      <h2 class="text-2xl font-bold">2. Botões (6 famílias × 6 estados)</h2>
      <div class="flex flex-col gap-6">
        ${variants
          .map(
            ([v, lbl]) => `
          <div class="p-5 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-3">
            <strong class="text-sm text-[#18181B]">Botão ${lbl}</strong>
            <div class="flex flex-wrap gap-3 items-center">
              ${states.map(([st]) => createButton({ label: 'Botão', variant: v, size: 'md', state: st })).join('')}
            </div>
          </div>
        `
          )
          .join('')}
      </div>
    </section>

    <section class="flex flex-col gap-6 text-left">
      <h2 class="text-2xl font-bold">3. Formulários, Badges, Alertas, Espectro SCARPA &amp; Bottom Sheet</h2>
      <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-5">
        ${createTextInput({ label: 'Padrão', state: 'default' })}
        ${createTextInput({ label: 'Foco', state: 'focus' })}
        ${createTextInput({ label: 'Erro', state: 'error' })}
        ${createTextInput({ label: 'Desativado', state: 'disabled' })}
      </div>
      <div class="flex flex-wrap gap-2">
        ${createDSBadge('Sapatilha', 'neutral')}
        ${createDSBadge('#1 Mais Vendido', 'brand', true)}
        ${createDSBadge('DYNO Pro', 'dark')}
        ${createDSBadge('Em estoque', 'success', true)}
        ${createDSBadge('Esgotado', 'error')}
        ${createDSBadge('Lançamento', 'info')}
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        ${createDSAlert('success', 'Item adicionado', 'Sua sapatilha já está no carrinho.')}
        ${createDSAlert('info', 'Troca grátis indoor', 'Provou apenas no ginásio? Primeira troca sem custo.')}
      </div>
      <div class="flex flex-wrap gap-8 items-start">
        <div class="p-6 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-3 w-full max-w-[300px]">
          <strong class="text-xs tracking-[0.08em] text-[#CA8A04]">ESPECTRO TÉCNICO</strong>
          ${createTechSpectrum('Curvatura', 5, '5/5 · Agressiva')}
          ${createTechSpectrum('Assimetria', 4, '4/5 · Alta')}
          ${createTechSpectrum('Rigidez', 3, '3/5 · Sensível')}
        </div>
        ${createCleanBottomSheet()}
      </div>
    </section>
  `;
}
