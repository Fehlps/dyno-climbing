# DYNO — Design System (v1.0)

Sistema de design fundamentado em **escala de 4px**, **heurísticas de usabilidade da Nielsen Norman Group**, **princípios da Gestalt** e **conformidade WCAG 2.1 nível AA (mínimo)** para os breakpoints **Desktop (`1920px`)**, **Tablet (`768px`)** e **Mobile (`360px`)**.

---

## 1. Fundamentos & Tokens

### 1.1 Escala Espacial de 4px
Todo espaçamento, altura de componente, raio de borda e margem deriva de múltiplos de **4px** (`0.25rem`). Isso garante ritmo vertical previsível e alinhamento pixel-perfect.

| Token | Valor | Rem | Uso Principal (Gestalt) |
| :--- | :--- | :--- | :--- |
| `--space-1` | `4px` | `0.25rem` | Micro-espaçamento entre ícone e label ou badge |
| `--space-2` | `8px` | `0.5rem` | Espaço interno compacto (tags, gap entre metadados) |
| `--space-3` | `12px` | `0.75rem` | Padding vertical de botões pequenos, gap entre título e subtítulo |
| `--space-4` | `16px` | `1rem` | Gutter mobile (`360px`), padding padrão de cards compactos |
| `--space-5` | `20px` | `1.25rem` | Gutter tablet (`768px`) |
| `--space-6` | `24px` | `1.5rem` | Gutter desktop (`1920px`), padding interno padrão de cards |
| `--space-8` | `32px` | `2rem` | Separação entre blocos dentro de uma mesma seção |
| `--space-10` | `40px` | `2.5rem` | Margem de respiro entre cabeçalho de seção e conteúdo |
| `--space-12` | `48px` | `3rem` | Altura mínima de alvos interativos grandes (CTAs) |
| `--space-16` | `64px` | `4rem` | Espaçamento entre seções no Mobile (`360px`) |
| `--space-24` | `96px` | `6rem` | Espaçamento entre seções no Tablet (`768px`) |
| `--space-32` | `128px` | `8rem` | Espaçamento entre seções no Desktop (`1920px`) |

#### Aplicação da Gestalt no Espaçamento
1. **Lei da Proximidade (Razão 1:2 / 1:3):** O espaço entre itens de um mesmo grupo (ex.: nome do produto + preço = `8px`) deve ser no máximo metade do espaço que separa grupos distintos (ex.: preço + botão de ação = `20px`; distância entre cards = `24px`).
2. **Lei da Região Comum:** Agrupamentos funcionais (card de produto, caixa de compra estilo Amazon, resumo do carrinho) usam superfície elevada `#2E2E32` ou painel glass com borda sutil `1px solid rgba(255, 255, 255, 0.08)` para delimitar fronteiras claras sem linhas pesadas.
3. **Lei da Similaridade:** Todos os CTAs primários compartilham exatamente o mesmo formato (`#FCC44B`, texto `#18181A`, `font-weight: 600`, `border-radius: 12px`, altura mínima `48px`). Ações secundárias usam superfície glass/contorno.
4. **Lei da Figura-Fundo:** Sobre vídeos e fotos (Hero e Carrossel), aplica-se obrigatoriamente um *scrim* (gradiente escuro linear de `rgba(24,24,26,0.85)` para `transparent`) para que o texto nunca compita com o fundo em movimento.

---

### 1.2 Matriz de Cores & Auditoria WCAG 2.1 AA

Todas as combinações de texto e componentes interativos foram calculadas matematicamente seguindo a fórmula oficial de luminância relativa W3C WCAG 2.1 (mínimo exigido: **4.5:1** para texto normal, **3.0:1** para texto grande ≥24px/19px bold e elementos de UI).

| Token Semântico | Cor (Hex) | Sobre Fundo | Contraste Calculado | Status WCAG | Regra de Uso |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `--text-primary` | `#F5F5F7` | `#242424` (`--bg-base`) | **14.26:1** | **AAA** | Títulos, corpo principal, preços |
| `--text-secondary` | `#B8B8C0` | `#242424` (`--bg-base`) | **7.88:1** | **AAA** | Subtítulos, descrições, labels |
| `--text-muted` | `#9A9AA4` | `#242424` (`--bg-base`) | **5.57:1** | **AA+** | Metadados, legendas, placeholders |
| `--accent-amber` | `#FCC44B` | `#242424` (`--bg-base`) | **9.71:1** | **AAA** | Links de destaque, ícones ativos, foco |
| `--text-on-amber` | `#18181A` | `#FCC44B` (`--accent-amber`) | **11.09:1** | **AAA** | Texto obrigatório dentro de botões âmbar |
| `--text-primary` | `#F5F5F7` | `#1A1A1C` (`--bg-deep`) | **15.96:1** | **AAA** | Header escuro, footer, seções de vídeo |
| `--text-primary` | `#F5F5F7` | `#2E2E32` (`--surface-1`) | **12.42:1** | **AAA** | Texto principal em cards e inputs |
| `--text-secondary` | `#B8B8C0` | `#2E2E32` (`--surface-1`) | **6.86:1** | **AA+** | Descrições dentro de cards |
| `--accent-amber` | `#FCC44B` | `#2E2E32` (`--surface-1`) | **8.46:1** | **AAA** | Preços promocionais, avaliações, badges |
| `--text-primary` | `#F5F5F7` | `#2D2E4D` (Glass roxo 18%) | **11.98:1** | **AAA** | Texto sobre painéis Glassmorphism |
| `--text-secondary` | `#B8B8C0` | `#2D2E4D` (Glass roxo 18%) | **6.62:1** | **AA+** | Subtítulo sobre painéis Glassmorphism |
| `--status-success` | `#34D399` | `#242424` (`--bg-base`) | **8.07:1** | **AAA** | Em estoque, item adicionado, confirmação |
| `--status-error` | `#F87171` | `#242424` (`--bg-base`) | **5.61:1** | **AA+** | Erros de formulário, esgotado |
| `--status-info` | `#60A5FA` | `#242424` (`--bg-base`) | **6.11:1** | **AA+** | Avisos neutros, prazos de entrega |
| `--accent-purple` | `#4C52FC` | `#242424` (`--bg-base`) | **2.90:1** | **Restrito** | **Proibido em texto/ícone.** Uso exclusivo em gradientes Glass |

---

### 1.3 Glassmorphism Controlado (Regra do Roxo `#4C52FC`)
O glassmorphism é usado **sem exageros** — reservado apenas para elementos flutuantes ou de destaque que sobrepõem vídeo, 3D ou camadas profundas:
- **Onde usar:** Barra de navegação fixa ao rolar, controles de seta do carrossel, cards de coleção sobre vídeo, painel flutuante do visualizador 3D e modal/drawer de carrinho.
- **Onde NÃO usar:** Corpo de textos longos, formulários de checkout (onde clareza e foco absoluto são prioridade) e cards densos em sequência.
- **Receita padrão (`glass-dyno`):**
  ```css
  background: linear-gradient(
    135deg,
    rgba(76, 82, 252, 0.14) 0%,
    rgba(36, 36, 36, 0.72) 55%,
    rgba(252, 196, 75, 0.06) 100%
  );
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border: 1px solid rgba(255, 255, 255, 0.10);
  box-shadow: 0 12px 32px rgba(0, 0, 0, 0.32);
  ```

---

## 2. Sistema Tipográfico & Regras de Alinhamento

- **Família Única Coesa:** `Inter` (Google Fonts, gratuita, pesos `400`, `500`, `600`, `700`, `800`).
- **Regra de Alinhamento (Nielsen Norman):**
  - **Alinhamento à esquerda por padrão** em 95% da interface (textos corridos, descrições, cards, formulários, especificações, listas e títulos de seção). Facilita a varredura ocular em padrão F.
  - **Alinhamento central permitido apenas** em elementos isolados de altíssimo impacto: o wordmark `DYNO` na tela de carregamento (preloader) e o slogan/título principal do Hero se estiver ancorado em composição cinematográfica limpa (sem parágrafos longos centralizados).
- **Largura máxima de leitura:** `65ch` (~600px–680px) para parágrafos descritivos.

| Papel | Desktop (`1920px`) | Tablet (`768px`) | Mobile (`360px`) | Peso | Line-Height | Tracking |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Wordmark (`DYNO`)** | `28px` (nav) / `96px` (loader) | `24px` / `72px` | `20px` / `48px` | `800` | `0.95` | `-0.03em` |
| **Display / Hero H1** | `64px` | `48px` | `36px` | `700` | `1.08` | `-0.025em` |
| **Seção H2** | `40px` | `32px` | `28px` | `700` | `1.15` | `-0.02em` |
| **Card / Produto H3** | `24px` | `20px` | `20px` | `600` | `1.25` | `-0.015em` |
| **Subtítulo Coleção** | `18px` | `16px` | `16px` | `400` | `1.50` | `0em` |
| **Body Padrão** | `16px` | `16px` | `16px` | `400` | `1.60` | `0em` |
| **UI / Botão** | `16px` | `16px` | `16px` | `600` | `1.00` | `-0.005em` |
| **Caption / Meta** | `14px` | `14px` | `14px` | `500` | `1.40` | `0.01em` |
| **Overline / Tag** | `12px` | `12px` | `12px` | `600` | `1.33` | `0.08em` |

*(Nota: Tamanhos nunca descem abaixo de `12px`; corpo de texto nunca desce abaixo de `16px` no mobile para evitar zoom forçado e garantir leitura confortável.)*

---

## 3. Grid Responsivo & Quebras de Página

Verificação obrigatória nos três endpoints definidos:

| Endpoint | Largura Alvo | Container Máx. | Colunas | Gutter | Margem Lateral | Comportamento de Quebra |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Desktop** | `1920px` | `1440px` (centralizado) | `12` | `24px` | `64px` | Hero full-bleed (`100vw`), conteúdo interno em `1440px`. Mais vendidos: 4 colunas. Página de produto: 2 colunas assimétricas (7 col 3D + 5 col compra fixa). |
| **Tablet** | `768px` | `100%` | `8` | `20px` | `32px` | Navbar compacta com menu claro. Carrossel mantém controles visíveis. Mais vendidos: 2 colunas. Página de produto: 3D no topo (100%) + painel de compra abaixo em 2 subcolunas. |
| **Mobile** | `360px` | `100%` | `4` | `16px` | `16px` | Empilhamento vertical limpo, zero scroll horizontal. Alvos de toque ≥ `48px × 48px`. Carrossel suporta arraste (swipe) + setas acessíveis. CTA de compra sempre acessível. |

---

## 4. Arquitetura da Página & UX (Heurísticas Nielsen Norman)

### 4.1 Página Inicial (4 Dobras + Preloader)
1. **Preloader DYNO (`#0D0D0F`):** Texto `DYNO` centralizado em Inter Extra Bold (`-0.03em`). Ao concluir o carregamento (ou após ~1.2s para não frustrar o usuário), aplica máscara vazada e animação de zoom entrando pelo texto até revelar o Hero. Botão/respeito automático a `prefers-reduced-motion`.
2. **Dobra 1 — Hero Cinematográfico:** Vídeo em tela cheia de escalada esportiva de alta qualidade, com *scrim* lateral/inferior para contraste AA+, slogan **"Dê um DYNO para o próximo nível"**, breve subtítulo de lançamento da nova coleção e 2 CTAs claros (*Explorar Coleção* primário âmbar + *Ver Mais Vendidos* secundário glass).
3. **Dobra 2 — Novas Coleções de Sapatilhas (Carrossel Automático + Setas):**
   - 3 slides com vídeos em close-up de pessoas escalando com **3 modelos diferentes de sapatilha**.
   - Auto-rotação suave (ex.: 7s) com barra de progresso discreta, pausa ao passar o mouse/foco (WCAG 2.2.2) e setas esquerda/direita em estilo glass + indicadores clicáveis.
   - Cada slide apresenta **H2** (nome da coleção) + **Subtítulo** com diferenciais separados por `|` (ex.: `DYNO APEX` — `Boulder & Competição | Perfil Agressivo | Aderência em Micro-regletes`), alinhados à esquerda.
4. **Dobra 3 — Mais Vendidos (Ordenados + Filtros):**
   - Exibição em ordem de popularidade/vendas (com indicador sutil de ranking `#1`, `#2`, `#3` ou selo "Mais Vendido").
   - Filtros claros por categoria (*Todos*, *Sapatilhas*, *Hangboards*, *Fingerboards*) e seletor de ordenação (*Mais vendidos*, *Menor preço*, *Maior preço*, *Melhor avaliados*).
   - Cards limpos: imagem/preview, nome, 1 linha de benefício principal, avaliação em estrelas, preço e ação rápida (*Ver em 3D* / *Adicionar*).
5. **Dobra 4 — Sobre a DYNO & Propósito:**
   - Narrativa autêntica conectando **escalada indoor e outdoor**, com layout editorial assimétrico (texto à esquerda + mídia/destaques à direita), reforçando o tom jovem, sofisticado e zero agressivo.

### 4.2 Visualização de Produto, Carrinho e Checkout (Referência Amazon Simplificada)
Inspirado na clareza transacional da Amazon (preço, disponibilidade, escolha de tamanho, prazo e botão de compra imediatos), **eliminando a sobrecarga cognitiva** (*Progressive Disclosure* — NNG):
- **Acima da dobra do produto:**
  - **Esquerda (60%):** Visualizador **3D interativo** (rotação 360°, zoom suave, reset de câmera e indicador de interação) + miniaturas de ângulos/vídeo.
  - **Direita (40%) — Caixa de Compra Limpa:** Nome, avaliação resumida, preço + parcelamento claro, 1 frase de benefício real, seletor de tamanho/variação (quando aplicável), status de estoque (`Em estoque` em verde `#34D399`), botão primário **Adicionar ao carrinho** (`#FCC44B`) e botão secundário **Comprar agora** (glass).
- **Abaixo da dobra (sob demanda, sem poluir a primeira vista):**
  - Acordeões/abas limpas para: *Sobre este equipamento* (linguagem humana), *Especificações técnicas* (ocultas inicialmente, abrem com 1 clique) e *Avaliações reais*.
- **Carrinho (Drawer lateral):** Resumo visual, controle de quantidade (`-` / `+` com 44px+), remoção sem atrito, cálculo de frete simulado e botão direto para o Checkout.
- **Checkout Enxuto (3 passos claros com barra de progresso):**
  1. Dados & Entrega
  2. Pagamento (simulado, sem custo)
  3. Confirmação do Pedido (feedback imediato com número do pedido).

---

## 5. Microinterações & Acessibilidade Obrigatória

- **Estados de Foco (`:focus-visible`):** Contorno sólido de `2px` em `#FCC44B` com `outline-offset: 2px` em todos os botões, links, filtros e controles do carrossel.
- **Feedback Tátil (Microinterações inspiradas em `21st.dev`):**
  - Botões: leve elevação/brilho no hover e compressão sutil (`scale(0.98)`) no clique (`150ms`).
  - Cards: borda iluminada sutilmente e elevação controlada (`translateY(-4px)`) sem deslocar o layout vizinho.
  - Adicionar ao carrinho: transição de ícone no botão (`Adicionado ✓`) + pulso sutil no badge contador do carrinho + anúncio acessível via `aria-live="polite"`.
  - Filtros: pílula ativa deslizante (*sliding active indicator*) com transição suave.
  - Scroll reveal: entrada suave (`opacity: 0 → 1`, `translateY(20px → 0)`) disparada via `IntersectionObserver`.
- **Acessibilidade em Movimento:** Todas as animações respeitam `@media (prefers-reduced-motion: reduce)`. Vídeos de fundo têm botão discreto de pausar/reproduzir.
