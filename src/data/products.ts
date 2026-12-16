export type ProductCategory = 'sapatilhas' | 'hangboards' | 'fingerboards';
export type Model3DType = 'shoe-apex' | 'hangboard-monolith' | 'fingerboard-pocket';

export interface SpectrumMetric {
  label: string;
  level: number;
  valueText: string;
}

export interface ProductReview {
  author: string;
  grade: string;
  rating: number;
  comment: string;
  date: string;
}

export interface ProductLayerNote {
  part: string;
  detail: string;
}

export interface Product {
  id: string;
  rank: number;
  name: string;
  category: ProductCategory;
  categoryLabel: string;
  price: number;
  rating: number;
  reviewCount: number;
  inStock: boolean;
  shortBenefit: string;
  description: string;
  stretchNote?: string;
  sizes?: number[];
  unavailableSizes?: number[];
  model3D: Model3DType;
  studioImage: string;
  gallery: string[];
  spin360Frames?: string[];
  spectra: SpectrumMetric[];
  layers: ProductLayerNote[];
  techSpecs: [string, string][];
  reviews: ProductReview[];
}

export interface CollectionSlide {
  id: string;
  productId: string;
  h2: string;
  subtitle: string; // Separado por | conforme especificação
  year: number;
  desc: string;
  imageUrl: string;
}

export const COLLECTION_SLIDES: CollectionSlide[] = [
  {
    id: 'apex',
    productId: 'dyno-apex-pro',
    h2: 'DYNO APEX PRO FIT × SCARPA',
    subtitle: 'Collab Oficial Boulder 2026 | Perfil Agressivo | Aderência em Micro-regletes',
    year: 2026,
    desc: 'Ajuste de precisão na rocha natural. Fechamento em velcro de alta tração e borracha moldada para micro-regletes e negativos fortes.',
    imageUrl: '/images/col-apex-outdoor.jpg',
  },
  {
    id: 'monolith',
    productId: 'dyno-monolith-hangboard',
    h2: 'DYNO MONOLITH',
    subtitle: 'Hangboard CNC Freijó | Progressão 35mm a 14mm | Bordas R6 Anti-Calos',
    year: 2026,
    desc: 'Força real de dedos construída em sessões curtas. Madeira maciça usinada em CNC com tato gentil para a pele mesmo sob carga máxima.',
    imageUrl: '/images/col-monolith-hangboard.jpg',
  },
  {
    id: 'indoor',
    productId: 'dyno-apex-pro',
    h2: 'DYNO INDOOR',
    subtitle: 'Escalada Indoor 2026 | Leitura de Via | Sensibilidade em Volumes',
    year: 2026,
    desc: 'Do aquecimento no colchão à leitura da sequência no ginásio. A mesma resposta imediata da DYNO APEX PRO FIT em volumes e boulders técnicos.',
    imageUrl: '/images/col-indoor-climber.jpg',
  },
];

export const PRODUCTS: Product[] = [
  {
    id: 'dyno-apex-pro',
    rank: 1,
    name: 'DYNO APEX PRO FIT · Collab SCARPA',
    category: 'sapatilhas',
    categoryLabel: 'Sapatilha · Collab SCARPA',
    price: 749,
    rating: 4.9,
    reviewCount: 128,
    inStock: true,
    shortBenefit: 'Precisão em micro-regletes e heel hook estável para boulder e negativos.',
    description:
      'Projetada em colaboração com a engenharia italiana SCARPA para quem busca sensibilidade imediata nos pés sem abrir mão de estrutura em negativos fortes. A DYNO APEX PRO FIT combina cabedal em microfibra sintética respirável, biqueira com borracha estendida para toe hooks seguros, calcanhar moldado sem pontos vazios e fechamento em velcro de alta tração.',
    stretchNote: 'Cabedal sintético em microfibra: laceamento mínimo desde o primeiro dia.',
    sizes: [36, 37, 38, 39, 40, 41, 42, 43],
    unavailableSizes: [43],
    model3D: 'shoe-apex',
    studioImage: '/images/apex-1.jpg',
    gallery: [
      '/images/apex-1.jpg',
      '/images/apex-2.jpg',
      '/images/apex-3.jpg',
      '/images/apex-4.jpg',
    ],
    spin360Frames: [
      '/images/spin-apex-hd/angle_00.jpg',
      '/images/spin-apex-hd/angle_01.jpg',
      '/images/spin-apex-hd/angle_02.jpg',
      '/images/spin-apex-hd/angle_03.jpg',
      '/images/spin-apex-hd/angle_04.jpg',
      '/images/spin-apex-hd/angle_05.jpg',
      '/images/spin-apex-hd/angle_06.jpg',
      '/images/spin-apex-hd/angle_07.jpg',
    ],
    spectra: [
      { label: 'Curvatura (Downturn)', level: 5, valueText: '5/5 · Agressiva' },
      { label: 'Assimetria', level: 4, valueText: '4/5 · Alta' },
      { label: 'Rigidez', level: 3, valueText: '3/5 · Sensível' },
    ],
    layers: [
      { part: 'Solado 3.5mm', detail: 'Borracha de alta fricção moldada em curvatura agressiva.' },
      { part: 'Cabedal Microfibra', detail: 'Respirável, vegano e com estabilidade dimensional.' },
      { part: 'Calcanhar 3D + Velcro', detail: 'Encaixe firme sem folga em heel hooks de volume.' },
    ],
    techSpecs: [
      ['Sola', 'Borracha de alta aderência 3.5mm (Shore A 72)'],
      ['Cabedal', 'Microfibra sintética respirável (100% vegana)'],
      ['Entressola', 'Flexan dinâmica 1.0mm com suporte no arco'],
      ['Fechamento', 'Velcro de alta tração com argola metálica'],
      ['Peso (meio par 40 BR)', '215g'],
      ['Terreno ideal', 'Boulder indoor/outdoor, negativos e tetos'],
    ],
    reviews: [
      { author: 'Lucas M.', grade: 'V7 · Boulder', rating: 5, comment: 'O calcanhar não escapa em heel hook de volume. Melhor sensibilidade que já usei.', date: 'Há 5 dias' },
      { author: 'Camila R.', grade: '7b · Esportiva', rating: 5, comment: 'Usei o guia de numeração no modo Performance e encaixou perfeita sem machucar os dedos.', date: 'Há 2 semanas' },
    ],
  },
  {
    id: 'dyno-monolith-hangboard',
    rank: 2,
    name: 'DYNO MONOLITH Hangboard',
    category: 'hangboards',
    categoryLabel: 'Hangboard · Treino Fixo',
    price: 429,
    rating: 4.9,
    reviewCount: 94,
    inStock: true,
    shortBenefit: 'Madeira freijó usinada CNC com bordas gentis para a pele e progressão de 35mm a 14mm.',
    description:
      'O MONOLITH foi esculpido para transformar 20 minutos em casa em força real na rocha. Usinado em madeira maciça freijó com acabamento acetinado e marcação DYNO. gravada a laser, preserva a pele dos dedos em sessões frequentes de suspensão e oferece regletes padronizados (35mm, 20mm e 14mm), jug superior e slopers de 20° e 35°.',
    model3D: 'hangboard-monolith',
    studioImage: '/images/monolith-1.jpg',
    gallery: [
      '/images/monolith-1.jpg',
      '/images/monolith-2.jpg',
      '/images/monolith-3.jpg',
      '/images/monolith-4.jpg',
    ],
    spectra: [
      { label: 'Conforto para a pele', level: 5, valueText: '5/5 · Madeira CNC' },
      { label: 'Progressão de força', level: 5, valueText: '5/5 · 35mm a 14mm' },
      { label: 'Instalação residencial', level: 4, valueText: '4/5 · Kit incluso' },
    ],
    layers: [
      { part: 'Base estrutural laminada', detail: 'Distribui carga uniformemente no batente ou parede.' },
      { part: 'Corpo CNC Freijó', detail: 'Usinagem milimétrica com raio R6 anti-calos.' },
      { part: 'Fixação em aço', detail: '6 parafusos estruturais + ponto âmbar central de referência.' },
    ],
    techSpecs: [
      ['Material', 'Madeira maciça Freijó certificada (usinagem CNC)'],
      ['Dimensões', '56cm × 15cm × 4.8cm'],
      ['Agarras', 'Jugs, Slopers 20°/35°, Regletes 35mm, 20mm, 14mm e bidedos'],
      ['Raio das bordas', 'R6 ergonômico anti-calos'],
      ['Peso', '1.85 kg'],
      ['Incluso', '6 parafusos estruturais + buchas + gabarito de furação'],
    ],
    reviews: [
      { author: 'Rafael T.', grade: 'V6 · Indoor', rating: 5, comment: 'Acabamento impecável, parece peça de marcenaria fina na parede da sala.', date: 'Há 1 semana' },
    ],
  },
  {
    id: 'dyno-pocket-block',
    rank: 3,
    name: 'DYNO POCKET BLOCK',
    category: 'fingerboards',
    categoryLabel: 'Fingerboard · Portátil',
    price: 189,
    rating: 4.9,
    reviewCount: 112,
    inStock: true,
    shortBenefit: 'Aquecimento seguro na rocha ou treino com peso em qualquer lugar — cabe na mochila.',
    description:
      'O POCKET BLOCK elimina o risco de começar a escalar com os tendões frios. Com apenas 290g e corda dinâmica de 6mm inclusa, pode ser pendurado em um galho, barra fixa ou usado com anilha no chão.',
    model3D: 'fingerboard-pocket',
    studioImage: '/images/pocket-1.jpg',
    gallery: [
      '/images/pocket-1.jpg',
      '/images/pocket-2.jpg',
      '/images/pocket-3.jpg',
      '/images/pocket-4.jpg',
    ],
    spectra: [
      { label: 'Portabilidade', level: 5, valueText: '5/5 · 290g na mochila' },
      { label: 'Versatilidade', level: 5, valueText: '5/5 · 20mm + Pinça + Mono' },
      { label: 'Conforto para a pele', level: 5, valueText: '5/5 · Freijó lixado' },
    ],
    layers: [
      { part: 'Bloco Freijó maciço', detail: '4 faces de treino (20mm, 12mm, pinça e mono).' },
      { part: 'Corda dinâmica 6mm', detail: 'Ajuste rápido para barra, árvore ou anilha.' },
      { part: 'Inlay Âmbar', detail: 'Marcação tátil de orientação de pegada.' },
    ],
    techSpecs: [
      ['Material', 'Madeira maciça Freijó com acabamento em óleo natural'],
      ['Dimensões', '14cm × 9.5cm × 4cm'],
      ['Faces', 'Reglete 20mm, Reglete 12mm, Pinça 40mm e Mono ergonômico'],
      ['Carga máxima testada', '160 kg'],
      ['Peso', '290g (com corda de 6mm)'],
    ],
    reviews: [
      { author: 'Pedro H.', grade: 'V8 · Outdoor', rating: 5, comment: 'Nunca mais saio pra escalar sem ele. Aquecer 10 min antes muda completamente o rendimento.', date: 'Há 3 dias' },
    ],
  },
];

export function formatBRL(value: number): string {
  return value.toLocaleString('pt-BR', { style: 'currency', currency: 'BRL' });
}
