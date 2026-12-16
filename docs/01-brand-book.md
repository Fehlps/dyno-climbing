# DYNO — Manual de Marca & Identidade Visual (v1.0)

> **Slogan:** *"Dê um DYNO para o próximo nível."*  
> **Categoria:** Equipamentos de escalada esportiva, boulder e treinamento (Sapatilhas, Hangboards e Fingerboards).  
> **Direção Estética:** Jovem, minimalista, cinematográfica e precisa — inspirada na engenharia limpa e espacialidade da Tesla, sobre paleta escura tática (`#242424`) com acentos em Âmbar (`#FCC44B`) e profundidade em Glassmorphism com gradiente Roxo (`#4C52FC`).

---

## 1. Estratégia de Marca

### 1.1 Posicionamento (*Onlyness Statement*)
A **DYNO** é a única marca brasileira de equipamentos de escalada projetada com rigor de engenharia industrial e estética contemporânea para escaladores que transitam entre o ginásio (indoor) e a rocha (outdoor), unindo precisão anatômica, leveza visual e performance acessível.

### 1.2 Propósito, Visão e Valores
- **Propósito:** Tornar cada movimento na parede mais consciente, seguro e fluido — transformando o treino diário no fingerboard em confiança real no boulder e na via esportiva.
- **Indoor & Outdoor como um único fluxo:** Acreditamos que a escalada moderna nasce na constância do treino em casa ou no ginásio (hangboards e fingerboards) e se expressa na liberdade da rocha (sapatilhas de precisão). A DYNO existe para conectar esses dois mundos sem excesso de ruído visual.
- **Valores:**
  1. **Precisão silenciosa:** Tecnologia que se sente no pé e nos dedos, sem precisar gritar em gráficos poluídos.
  2. **Evolução sustentável:** Progredir de grau com inteligência, prevenção de lesões e equipamentos ergonômicos.
  3. **Abertura e respeito:** A escalada acolhe quem está no V0 e quem projeta o V12 com a mesma seriedade.

### 1.3 Tensões Criativas (Personalidade)
| Somos | Nunca somos |
| :--- | :--- |
| **Precisos e técnicos** | Frios, distantes ou elitistas |
| **Jovens e contemporâneos** | Infantis, barulhentos ou exagerados |
| **Sofisticados e minimalistas** | Complexos ou difíceis de usar |
| **Encorajadores e diretos** | Agressivos, intimidadores ou "hardcore tóxico" |

### 1.4 Tom de Voz & Redação
- **Direto, claro e acolhedor.** Frases curtas, verbos ativos e benefícios práticos antes do jargão técnico.
- **Sem tom agressivo:** Nunca usamos expressões como *"destrua a parede"*, *"esmague seus limites"* ou *"sem desculpas"*. Preferimos *"precisão em micro-regletes"*, *"ajuste que acompanha o seu ritmo"* e *"evolução consistente a cada sessão"*.
- **Progressão de informação:** Na vitrine e na página de produto, falamos primeiro de **sensação e uso** (ex.: aderência, conforto, perfil da sola); detalhes técnicos aprofundados (dureza Shore A, gramatura, composição exata) ficam organizados em seções expansíveis sob demanda.

---

## 2. Identidade Verbal & Wordmark

### 2.1 Construção do Logotipo (Wordmark Primário)
Por decisão estratégica da fase 1, a assinatura da marca é puramente tipográfica, conferindo solidez, tensão cinética (remetendo ao movimento dinâmico *dyno*) e leitura instantânea em qualquer escala:

- **Família:** `Inter`
- **Peso:** `800` (Extra Bold)
- **Caixa:** Sempre em **MAIÚSCULAS** (`DYNO`)
- **Tracking (Letter-spacing):** `-0.03em` (**-3%**) — letras fortemente aproximadas para formar um bloco monolítico e dinâmico.
- **Ajuste óptico (Kerning):** O par `Y–N` e `D–Y` deve manter `font-kerning: normal` e `font-feature-settings: "kern" 1, "ss01" 1` para evitar lacuna óptica excessiva sob o braço direito do `Y`.

```css
.dyno-wordmark {
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  font-weight: 800;
  letter-spacing: -0.03em;
  text-transform: uppercase;
  line-height: 0.95;
  font-kerning: normal;
}
```

### 2.2 Área de Proteção e Redução Mínima
- **Área de respiro (Clear Space):** Equivalente à altura da letra `O` (`1x`) em todos os quatro lados.
- **Tamanho mínimo digital:** `20px` de altura de caixa (wordmark completo) ou `16px` para o monograma `D` em favicon.
- **Versões aprovadas:**
  1. **Principal (Dark Mode):** `#F5F5F7` sobre `#242424` ou `#1A1A1C`.
  2. **Destaque / Preloader:** `#F5F5F7` vazado sobre preto `#0D0D0F` com transição de zoom-through para o conteúdo do site.
  3. **Monocromática Clara (impressão/etiquetas):** `#18181A` sobre superfícies claras ou sobre `#FCC44B`.
  4. **Âmbar (selo especial):** `#FCC44B` exclusivamente sobre `#242424` ou `#1A1A1C`.

### 2.3 Usos Proibidos
- Não aplicar gradiente roxo diretamente como preenchimento do logotipo em textos pequenos.
- Não distorcer proporções, adicionar sombra pesada (drop shadow difusa), contorno colorido ou alterar o tracking de `-0.03em`.
- Não escrever `Dyno` ou `dyno` na assinatura oficial da marca (no texto corrido, usar **DYNO**).

---

## 3. Sistema Cromático (Regra 60–30–10)

A arquitetura de cores prioriza conforto visual em ambientes escuros, foco absoluto nas fotografias/vídeos e contraste garantido em **WCAG AA** (com a maioria das combinações atingindo **AAA**).

| Papel | Proporção | Nome | Hex | Uso Principal |
| :--- | :--- | :--- | :--- | :--- |
| **Superfície Base** | **60%** | Grafite Rocha (Base) | `#242424` | Fundo principal do site e páginas de produto |
| **Profundidade** | (parte dos 60%) | Ônix Noturno | `#1A1A1C` | Preloader, footer, barras de contraste e seções de vídeo |
| **Estrutura / Texto** | **30%** | Magnésio Claro | `#F5F5F7` | Títulos, corpo principal, ícones ativos |
| **Estrutura / Superfície** | (parte dos 30%) | Ardósia Elevada | `#2E2E32` | Cards, inputs, painéis e superfícies elevadas |
| **Estrutura / Apoio** | (parte dos 30%) | Névoa Cinza | `#B8B8C0` | Subtítulos, descrições e metadados secundários |
| **Acento Primário** | **10%** | Âmbar Energia | `#FCC44B` | CTAs primários, indicadores ativos, foco, badges de destaque |
| **Acento Glass (Restrito)** | **< 5%** | Roxo Cinético | `#4C52FC` | **Exclusivamente** em gradientes translúcidos de glassmorphism (`8%` a `18%` de opacidade) e halos sutis atrás de vidro |

> **Regra de ouro do Roxo `#4C52FC`:** Nunca usar `#4C52FC` como cor de texto ou botão sólido com texto escuro/claro sobre `#242424` (contraste direto é `2.90:1`, reprovado em WCAG). Ele atua somente como camada luminosa em gradientes de vidro (`rgba(76, 82, 252, 0.14)` a `rgba(252, 196, 75, 0.08)`), sempre sob texto `#F5F5F7`.

> **Regra de ouro do Âmbar `#FCC44B`:** Sempre que `#FCC44B` for cor de fundo (botões, tags, badges), o texto interno deve ser `#18181A` (contraste `11.09:1`) ou `#242424` (`9.71:1`). **Nunca usar texto branco sobre `#FCC44B`** (`1.60:1`).

---

## 4. Direção de Arte, Fotografia e Vídeo

### 4.1 Estética Visual (Estilo Tesla aplicado à Escalada)
- **Respiro cinematográfico:** Uma ideia principal por dobra (*one focal point per viewport*). Vídeos e modelos 3D respiram em tela cheia ou enquadramentos generosos.
- **Iluminação:** Contraste direcional (luz lateral marcando textura de granito, magnésio no ar e anatomia da sapatilha), evitando cores neon saturadas ou filtros artificiais.
- **Enquadramentos de produto:**
  - **Hero:** Planos abertos e cinematográficos de escalada esportiva e boulder, ritmo fluido, com gradiente escuro na base/lateral para garantir legibilidade AA+ da tipografia.
  - **Coleções de Sapatilhas (Carrossel):** Planos fechados (*close-ups*) nos pés em movimento — pisada em micro-regletes, *heel hook* e *toe hook* — destacando diferentes modelos e estilos de escalada.
  - **Produtos em 3D:** Iluminação de estúdio limpa (*rim light* âmbar sutil + luz principal neutra) permitindo rotação suave em 360° sem poluir a tela.

### 4.2 Movimento & Preloader Assinatura
- **Abertura (Preloader DYNO):** Tela preta (`#0D0D0F`), wordmark `DYNO` centralizado. Ao finalizar o carregamento, o texto se torna uma máscara vazada (recorte transparente revelando o vídeo do Hero por trás) e amplia suavemente em direção à câmera (*zoom-through*), pousando dentro do site. Respeita `prefers-reduced-motion` com um *fade* rápido e limpo.
- **Transições de scroll:** Revelações suaves com curvas de desaceleração natural (`cubic-bezier(0.22, 1, 0.36, 1)`), nunca quicantes ou abruptas.

---

## 5. Linha de Produtos (Arquitetura de Portfólio)

Para a loja oficial da DYNO, o portfólio inicial organiza-se em **3 famílias principais**:

1. **Sapatilhas (3 Coleções de Lançamento):**
   - **DYNO APEX** — *Boulder & Competição | Perfil Agressivo | Sola Vibram-grade 3.5mm*
   - **DYNO LINE** — *Esportiva & Precisão | Perfil Moderado | Equilíbrio Tensão & Conforto*
   - **DYNO BASE** — *Indoor & Evolução | Perfil Neutro | Conforto para Longas Sessões*
2. **Hangboards (Treino Fixo):**
   - **DYNO MONOLITH** — Madeira freijó usinada CNC, regletes ergonômicos (35mm, 20mm, 14mm) e slopers 20°/35°.
   - **DYNO SLATE PRO** — Compacto para batentes residenciais, bordas arredondadas anti-calos.
3. **Fingerboards Portáteis (Aquecimento & Viagem):**
   - **DYNO POCKET BLOCK** — Bloco portátil de corda para aquecimento na rocha ou no ginásio (reglete 20mm, pinça e mono).
   - **DYNO DUO GRIP** — Par de blocos independentes para suspensão unilateral e treino de core.
