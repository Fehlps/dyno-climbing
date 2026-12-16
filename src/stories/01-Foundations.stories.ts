import type { Meta, StoryObj } from '@storybook/html';

const meta: Meta = {
  title: '01 · Brand Book & Foundations/Identidade DYNO.',
  parameters: { layout: 'padded' },
};
export default meta;

export const LogotipoDYNO: StoryObj = {
  render: () => `
    <div class="max-w-[1120px] flex flex-col gap-8 text-left">
      <div>
        <span class="text-xs font-semibold tracking-[0.08em] text-[#CA8A04]">CAPÍTULO 02 · SISTEMA DE LOGOTIPO</span>
        <h2 class="text-3xl font-bold tracking-[-0.02em] text-[#18181B] mt-1">Assinatura DYNO. — Inter Extra Bold (-3%) + Ponto Âmbar</h2>
      </div>
      <div class="grid grid-cols-1 md:grid-cols-3 gap-6">
        <div class="p-10 rounded-2xl bg-[#242424] flex flex-col items-center gap-3">
          <div class="dyno-wordmark text-6xl text-white">DYNO<span class="text-[#FCC44B]">.</span></div>
          <span class="text-xs text-[#A1A1AA]">Fundo Escuro (#242424)</span>
        </div>
        <div class="p-10 rounded-2xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col items-center gap-3">
          <div class="dyno-wordmark text-6xl text-[#242424]">DYNO<span class="text-[#FCC44B]">.</span></div>
          <span class="text-xs text-[#52525B]">Fundo Claro (#FFFFFF)</span>
        </div>
        <div class="p-10 rounded-2xl bg-[#FCC44B] flex flex-col items-center gap-3">
          <div class="dyno-wordmark text-6xl text-[#18181B]">DYNO.</div>
          <span class="text-xs text-[#18181B]">Monocromática (11.09:1 AAA)</span>
        </div>
      </div>
    </div>
  `,
};

export const CoresProporcaoEGlass: StoryObj = {
  render: () => `
    <div class="max-w-[1120px] flex flex-col gap-8 text-left">
      <div>
        <span class="text-xs font-semibold tracking-[0.08em] text-[#CA8A04]">CAPÍTULO 03 · ARQUITETURA DE CORES</span>
        <h2 class="text-3xl font-bold tracking-[-0.02em] text-[#18181B] mt-1">Equilíbrio Claro/Escuro · Proporção 60/30/10</h2>
      </div>
      <div class="flex h-28 rounded-xl overflow-hidden border border-[#E4E4E7]">
        <div class="w-[60%] bg-[#F4F4F5] p-4 flex items-end text-xs font-semibold text-[#52525B]">60% Neutros (#FFFFFF / #F4F4F5)</div>
        <div class="w-[30%] bg-[#242424] p-4 flex items-end text-xs font-semibold text-white">30% Grafite (#242424)</div>
        <div class="w-[10%] bg-[#FCC44B] p-4 flex items-end text-xs font-semibold text-[#18181B]">10% Âmbar</div>
      </div>
      <div class="p-8 rounded-2xl bg-[#18181B]">
        <div class="dyno-glass-surface p-6 rounded-xl">
          <span class="text-[11px] font-semibold tracking-[0.08em] text-[#FCC44B]">APLICAÇÃO RESTRITA DE GLASS</span>
          <p class="text-base font-semibold text-white mt-1">Gradiente #4C52FC (7%–8%) + Ruído Sutil + Blur 20px</p>
          <p class="text-sm text-[#D4D4D8] mt-1">Reservado apenas para superfícies flutuantes sobre vídeo/mídia escura. Nunca em botões, inputs ou bottom sheets.</p>
        </div>
      </div>
    </div>
  `,
};
