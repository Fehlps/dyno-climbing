import type { Meta, StoryObj } from '@storybook/html';
import { createTextInput, createDSBadge, createDSAlert, createTechSpectrum } from '../components/ds-components';

const meta: Meta = {
  title: '02 · Componentes/Formulários & Feedback',
  parameters: { layout: 'padded' },
};
export default meta;

export const CamposDeTexto4Estados: StoryObj = {
  render: () => `
    <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      ${createTextInput({ label: 'Padrão', state: 'default' })}
      ${createTextInput({ label: 'Foco', state: 'focus' })}
      ${createTextInput({ label: 'Erro', state: 'error' })}
      ${createTextInput({ label: 'Desativado', state: 'disabled' })}
    </div>
  `,
};

export const BadgesAlertasEEspectroScarpa: StoryObj = {
  render: () => `
    <div class="flex flex-col gap-8 items-start">
      <div class="flex flex-wrap gap-2">
        ${createDSBadge('Neutro', 'neutral')}
        ${createDSBadge('Mais Vendido', 'brand', true)}
        ${createDSBadge('DYNO Pro', 'dark')}
        ${createDSBadge('Em estoque', 'success', true)}
        ${createDSBadge('Esgotado', 'error')}
        ${createDSBadge('Novo', 'info')}
      </div>
      <div class="grid grid-cols-1 md:grid-cols-2 gap-4">
        ${createDSAlert('success', 'Item adicionado', 'Sua sapatilha já está no carrinho.')}
        ${createDSAlert('warning', 'Últimas unidades', 'Restam apenas 2 pares no tamanho 40 BR.')}
        ${createDSAlert('error', 'CEP não encontrado', 'Confira os 8 dígitos para calcular o frete.')}
        ${createDSAlert('info', 'Troca grátis indoor', 'Provou apenas no ginásio? Primeira troca sem custo.')}
      </div>
      <div class="p-6 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-4 w-full max-w-[320px]">
        <span class="text-xs font-semibold tracking-[0.08em] text-[#CA8A04]">ESPECTRO TÉCNICO (REF. SCARPA)</span>
        ${createTechSpectrum('Curvatura (Downturn)', 4, '4/5 · Agressiva')}
        ${createTechSpectrum('Assimetria', 4, '4/5 · Alta')}
        ${createTechSpectrum('Rigidez', 3, '3/5 · Média')}
      </div>
    </div>
  `,
};
