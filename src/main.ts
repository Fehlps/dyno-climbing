import './styles/site.css';
import {
  COLLECTION_SLIDES,
  PRODUCTS,
  formatBRL,
  type Product,
  type ProductCategory,
} from './data/products';
import { renderIcon } from './components/icons';
import {
  mountProductViewer3D,
  type Viewer3DHandle,
} from './three/productViewer3D';
import { mountTurntable360 } from './components/Turntable360Viewer';
import { mountPurposeGallery } from './components/PurposeGallery';

interface CartItem {
  product: Product;
  size?: number;
  qty: number;
}

// ============================================================================
// STATE
// ============================================================================
let activeCategory: 'todos' | ProductCategory = 'todos';
let activeSort: 'rank' | 'price-asc' | 'price-desc' | 'rating' = 'rank';
let currentProduct: Product | null = null;
let selectedSize: number | undefined = undefined;
let activeViewer: Viewer3DHandle | null = null;
let lastHomeScrollY = 0;
let cart: CartItem[] = [];
let checkoutStep: 1 | 2 | 3 = 1;
let checkoutShippingMethod: 'standard' | 'express' = 'standard';
let checkoutPaymentMethod: 'card' | 'pix' = 'card';
let checkoutInstallments = 6;
let checkoutDeliveryData = { name: '', email: '', cep: '', address: '', complement: '' };
let lastOrderNumber = '';

// PDP Sticky Footer smart visibility state
let pdpBuyActionsVisible = true;
let pdpAddedToCart = false;
let pdpBuyObserver: IntersectionObserver | null = null;

// Full-Bleed Cinematic Carousel State
let slideIndex = 0;
let carouselPaused = false;
let carouselTimer: number | null = null;

const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel);
const announce = (msg: string) => {
  const el = $('#a11y-announcer');
  if (el) {
    el.textContent = '';
    setTimeout(() => (el.textContent = msg), 40);
  }
};
const isMobileOrTablet = () => window.innerWidth < 1024;

// ============================================================================
// 1. PRELOADER DYNO. (Texto vazado -> Zoom-through)
// ============================================================================
function initPreloader() {
  const preloader = $('#dyno-preloader');
  const solidText = $('#preloader-solid-text');
  const cutoutText = $('#preloader-cutout-text');
  if (!preloader || !solidText || !cutoutText) return;

  if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    preloader.classList.add('fade-out');
    setTimeout(() => preloader.remove(), 300);
    return;
  }

  setTimeout(() => {
    cutoutText.setAttribute('fill', 'black');
    solidText.style.opacity = '0';
  }, 500);

  setTimeout(() => preloader.classList.add('zoom-through'), 850);
  setTimeout(() => preloader.classList.add('fade-out'), 1500);
  setTimeout(() => preloader.remove(), 2100);
}

// ============================================================================
// 2. ADAPTIVE HEADER (AAA contrast over both dark and white sections)
// ============================================================================
function updateNavbarTheme() {
  const inner = $('#navbar-inner');
  if (!inner) return;

  if (currentProduct) {
    inner.classList.remove('nav-transparent', 'nav-dark');
    inner.classList.add('nav-light');
    return;
  }

  // Transparent at the top of Hero — looks invisible over the Hero video
  if (window.scrollY < 48) {
    inner.classList.remove('nav-dark', 'nav-light');
    inner.classList.add('nav-transparent');
    return;
  }

  const probeY = 48;
  const sections = document.querySelectorAll<HTMLElement>('#home-view > section[data-nav-theme]');
  let isLight = false;
  for (const sec of sections) {
    const r = sec.getBoundingClientRect();
    if (r.top <= probeY && r.bottom >= probeY) {
      isLight = sec.dataset.navTheme === 'light';
    }
  }

  inner.classList.remove('nav-transparent');
  if (isLight) {
    inner.classList.remove('nav-dark');
    inner.classList.add('nav-light');
  } else {
    inner.classList.remove('nav-light');
    inner.classList.add('nav-dark');
  }
}

// ============================================================================
// 3. HERO VIDEO CONTROL + INTER-SECTION SCROLL PARALLAX & NAVBAR CONTRAST
// ============================================================================
function initScrollChoreography() {
  const heroSection = $('#hero');
  const heroVideo = $<HTMLVideoElement>('#hero-video');
  const heroToggle = $('#hero-video-toggle');
  const collectionsSection = $('#colecoes');
  const bestSellersSection = $('#mais-vendidos');

  if (heroVideo) {
    heroVideo.playbackRate = 1.0;
    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      heroVideo.pause();
      if (heroToggle) heroToggle.innerHTML = `${renderIcon('Play', 14)}<span>Reproduzir vídeo</span>`;
    }
  }

  heroToggle?.addEventListener('click', () => {
    if (!heroVideo) return;
    if (heroVideo.paused) {
      void heroVideo.play();
      heroToggle.innerHTML = `${renderIcon('Pause', 14)}<span>Pausar vídeo</span>`;
      heroToggle.setAttribute('aria-label', 'Pausar vídeo de fundo');
    } else {
      heroVideo.pause();
      heroToggle.innerHTML = `${renderIcon('Play', 14)}<span>Reproduzir vídeo</span>`;
      heroToggle.setAttribute('aria-label', 'Reproduzir vídeo de fundo');
    }
  });

  let ticking = false;
  const onScroll = () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => {
      updateNavbarTheme();

      if (!window.matchMedia('(prefers-reduced-motion: reduce)').matches && !currentProduct) {
        const vh = window.innerHeight;

        // Sticky Curtain Parallax Fold 1 (#hero) -> Fold 2 (#colecoes):
        // As #colecoes glides up over #hero, #hero recedes gently with subtle depth & opacity dim
        if (heroSection && collectionsSection) {
          const cr = collectionsSection.getBoundingClientRect();
          const overlap = Math.max(0, Math.min(1, (vh - cr.top) / Math.max(1, vh)));
          heroSection.style.filter = overlap > 0.01 ? `brightness(${(1 - overlap * 0.42).toFixed(3)})` : '';
          if (heroVideo) {
            heroVideo.style.transform = `translate3d(0, ${(overlap * -36).toFixed(1)}px, 0)`;
          }
        }

        // Sticky Curtain Parallax Fold 2 (#colecoes) -> Fold 3 (#mais-vendidos):
        // As #mais-vendidos rises over #colecoes, #colecoes dims subtly & its photo glides upward (zero zoom!)
        if (collectionsSection && bestSellersSection) {
          const br = bestSellersSection.getBoundingClientRect();
          const overlap = Math.max(0, Math.min(1, (vh - br.top) / Math.max(1, vh)));
          collectionsSection.style.filter = overlap > 0.01 ? `brightness(${(1 - overlap * 0.4).toFixed(3)})` : '';
          const activeLayer = collectionsSection.querySelector<HTMLElement>('.carousel-slide.opacity-100 .carousel-motion-layer');
          if (activeLayer) {
            activeLayer.style.transform = `translate3d(0, ${(overlap * -44).toFixed(1)}px, 0)`;
          }
        }
      }

      ticking = false;
    });
  };

  window.addEventListener('scroll', onScroll, { passive: true });
  window.addEventListener('resize', updateNavbarTheme, { passive: true });
  window.addEventListener('hashchange', () => setTimeout(updateNavbarTheme, 120));
  onScroll();
}

// ============================================================================
// 4. FULL-BLEED CINEMATIC COLLECTIONS CAROUSEL (100% WIDTH · SPOTLIGHT · 3D MOTION · CHROMA)
// ============================================================================
function renderCarousel() {
  const container = $('#carousel-slides-container');
  const indicators = $('#carousel-indicators');
  const wrapper = $('#collections-carousel');
  if (!container || !indicators || !wrapper) return;

  container.innerHTML = COLLECTION_SLIDES.map((s, idx) => {
    const active = idx === slideIndex;
    return `
      <div
        class="carousel-slide absolute inset-0 transition-opacity duration-700 ${
          active ? 'opacity-100 z-10' : 'opacity-0 z-0 pointer-events-none'
        }"
        aria-hidden="${!active}"
      >
        <!-- Full-bleed Photo (No Zoom, Crisp 1:1 Framing + Subtle Chromatic Edge Fringe) -->
        <div class="carousel-motion-layer absolute inset-0 overflow-hidden will-change-transform">
          <img
            src="${s.imageUrl}"
            alt="${s.h2}"
            class="w-full h-full object-cover"
          />
          <img
            src="${s.imageUrl}"
            alt=""
            aria-hidden="true"
            class="carousel-chroma-r pointer-events-none absolute inset-0 w-full h-full object-cover"
          />
          <img
            src="${s.imageUrl}"
            alt=""
            aria-hidden="true"
            class="carousel-chroma-b pointer-events-none absolute inset-0 w-full h-full object-cover"
          />
        </div>

        <!-- Deep Cinema Scrim for WCAG AAA Text Legibility -->
        <div
          class="pointer-events-none absolute inset-0"
          style="background:
            radial-gradient(ellipse 85% 80% at 50% 48%, rgba(13,13,15,0.08) 0%, rgba(13,13,15,0.72) 100%),
            linear-gradient(180deg, rgba(13,13,15,0.52) 0%, rgba(13,13,15,0.08) 28%, rgba(13,13,15,0.88) 100%)"
          aria-hidden="true"
        ></div>

        <!-- Slide Content aligned flush-left with 1440px grid -->
        <div class="absolute inset-x-0 bottom-20 z-20">
          <div class="max-w-[1440px] mx-auto px-4 tablet:px-8 desktop:px-16 text-left flex flex-col gap-3">
            <h2 class="text-[32px] tablet:text-[48px] desktop:text-[56px] font-bold tracking-[-0.025em] leading-[1.02] text-white">
              ${s.h2}
            </h2>
            <p class="text-sm tablet:text-lg text-[#E4E4E7] font-normal leading-snug max-w-[680px]">
              ${s.subtitle}
            </p>
            <div class="pt-2">
              <button
                type="button"
                data-open-product="${s.productId}"
                class="inline-flex items-center gap-2 h-11 px-5 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] font-semibold text-sm transition-colors"
              >
                <span>Ver produto</span>
                ${renderIcon('ArrowRight', 16)}
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
  }).join('');

  indicators.innerHTML = COLLECTION_SLIDES.map(
    (s, idx) => `
      <button
        type="button"
        data-slide-to="${idx}"
        aria-label="Ir para coleção ${s.h2}"
        class="group flex flex-col gap-1.5 text-left focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B] rounded"
      >
        <span class="text-[11px] font-semibold tracking-[0.06em] truncate ${
          idx === slideIndex ? 'text-[#FCC44B]' : 'text-white/60 group-hover:text-white'
        }">${s.h2}</span>
        <span class="w-full h-1 rounded-full bg-white/20 overflow-hidden block">
          <span class="block h-full bg-[#FCC44B] ${idx === slideIndex ? 'carousel-progress-active' : idx < slideIndex ? 'w-full' : 'w-0'}"></span>
        </span>
      </button>
    `
  ).join('');

  wrapper.classList.toggle('carousel-paused', carouselPaused);

  indicators.querySelectorAll<HTMLButtonElement>('[data-slide-to]').forEach((b) => {
    b.addEventListener('click', () => {
      slideIndex = Number(b.dataset.slideTo);
      renderCarousel();
      restartCarouselTimer();
    });
  });

  container.querySelectorAll<HTMLButtonElement>('[data-open-product]').forEach((b) => {
    b.addEventListener('click', () => {
      const prod = PRODUCTS.find((p) => p.id === b.dataset.openProduct);
      if (prod) openProductView(prod, true);
    });
  });
}

function restartCarouselTimer() {
  if (carouselTimer) window.clearInterval(carouselTimer);
  if (carouselPaused) return;
  carouselTimer = window.setInterval(() => {
    slideIndex = (slideIndex + 1) % COLLECTION_SLIDES.length;
    renderCarousel();
  }, 8000);
}

function initCarouselControls() {
  const prev = $('#carousel-prev');
  const next = $('#carousel-next');
  const pauseBtn = $('#carousel-pause-btn');
  const wrapper = $('#collections-carousel');
  const spotlight = $('#carousel-spotlight');

  prev?.addEventListener('click', () => {
    slideIndex = (slideIndex - 1 + COLLECTION_SLIDES.length) % COLLECTION_SLIDES.length;
    renderCarousel();
    restartCarouselTimer();
  });

  next?.addEventListener('click', () => {
    slideIndex = (slideIndex + 1) % COLLECTION_SLIDES.length;
    renderCarousel();
    restartCarouselTimer();
  });

  pauseBtn?.addEventListener('click', () => {
    carouselPaused = !carouselPaused;
    pauseBtn.innerHTML = carouselPaused
      ? `${renderIcon('Play', 14)}<span>Retomar</span>`
      : `${renderIcon('Pause', 14)}<span>Pausar</span>`;
    renderCarousel();
    if (carouselPaused && carouselTimer) window.clearInterval(carouselTimer);
    else restartCarouselTimer();
  });

  // Touch horizontal swipe on Collections carousel
  if (wrapper) {
    let sx = 0;
    let sy = 0;
    wrapper.addEventListener('touchstart', (e) => {
      sx = e.touches[0].clientX;
      sy = e.touches[0].clientY;
    }, { passive: true });
    wrapper.addEventListener('touchend', (e) => {
      const dx = e.changedTouches[0].clientX - sx;
      const dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 42 && Math.abs(dx) > Math.abs(dy) * 1.2) {
        slideIndex = dx < 0
          ? (slideIndex + 1) % COLLECTION_SLIDES.length
          : (slideIndex - 1 + COLLECTION_SLIDES.length) % COLLECTION_SLIDES.length;
        renderCarousel();
        restartCarouselTimer();
      }
    }, { passive: true });
  }

  // Smooth Cursor Spotlight + 3D Motion + Light Chromatic Reaction on the Full-Bleed Photo
  let targetX = 0;
  let targetY = 0;
  let curX = 0;
  let curY = 0;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (wrapper && !reducedMotion) {
    wrapper.addEventListener('pointermove', (e) => {
      const rect = wrapper.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      if (spotlight) {
        spotlight.style.setProperty('--mx', `${mx}px`);
        spotlight.style.setProperty('--my', `${my}px`);
      }
      targetX = (mx / Math.max(1, rect.width) - 0.5) * 2; // -1..1
      targetY = (my / Math.max(1, rect.height) - 0.5) * 2; // -1..1
    });

    wrapper.addEventListener('pointerleave', () => {
      targetX = 0;
      targetY = 0;
    });

    const animateMotion = () => {
      curX += (targetX - curX) * 0.08;
      curY += (targetY - curY) * 0.08;
      const layer = wrapper.querySelector<HTMLElement>('.carousel-slide.opacity-100 .carousel-motion-layer');
      if (layer) {
        const shift = (1.0 + Math.hypot(curX, curY) * 2.0).toFixed(2);
        layer.style.setProperty('--rgb-shift', `${shift}px`);
      }
      requestAnimationFrame(animateMotion);
    };
    requestAnimationFrame(animateMotion);
  }

  let touchStartX = 0;
  wrapper?.addEventListener('touchstart', (e) => (touchStartX = e.touches[0].clientX), { passive: true });
  wrapper?.addEventListener('touchend', (e) => {
    const dx = e.changedTouches[0].clientX - touchStartX;
    if (Math.abs(dx) > 48) {
      slideIndex =
        dx < 0
          ? (slideIndex + 1) % COLLECTION_SLIDES.length
          : (slideIndex - 1 + COLLECTION_SLIDES.length) % COLLECTION_SLIDES.length;
      renderCarousel();
      restartCarouselTimer();
    }
  });

  renderCarousel();
  restartCarouselTimer();
}

// ============================================================================
// 5. BEST SELLERS GRID (STUDIO PHOTOS, WHOLE CARD CLICKABLE, "VER PRODUTO")
// ============================================================================
function renderProductsGrid() {
  const grid = $('#products-grid');
  if (!grid) return;

  let list = PRODUCTS.filter((p) => activeCategory === 'todos' || p.category === activeCategory);
  if (activeSort === 'rank') list = [...list].sort((a, b) => a.rank - b.rank);
  else if (activeSort === 'price-asc') list = [...list].sort((a, b) => a.price - b.price);
  else if (activeSort === 'price-desc') list = [...list].sort((a, b) => b.price - a.price);
  else if (activeSort === 'rating') list = [...list].sort((a, b) => b.rating - a.rating);

  grid.innerHTML = list
    .map(
      (p) => `
      <article
        data-card-product="${p.id}"
        role="button"
        tabindex="0"
        aria-label="Ver produto ${p.name}"
        class="group cursor-pointer bg-white border border-[#E4E4E7] hover:border-[#242424]/40 rounded-2xl overflow-hidden flex flex-col justify-between text-left transition-all duration-200 hover:-translate-y-1 focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B]"
      >
        <div>
          <!-- Real Dark Studio Product Photo -->
          <div class="relative aspect-[4/3] bg-[#141416] overflow-hidden">
            <img
              src="${p.studioImage}"
              alt="${p.name} — foto de estúdio"
              loading="lazy"
              class="w-full h-full object-cover group-hover:scale-105 transition-transform duration-500"
            />
            <div class="absolute top-3 left-3 right-3 flex items-center justify-between gap-2">
              <span class="inline-flex items-center whitespace-nowrap shrink-0 px-2.5 py-1 rounded-full bg-[#FCC44B] text-[#18181B] text-xs font-bold tabular-nums">
                #${p.rank} Mais vendido
              </span>
              ${
                p.id === 'dyno-apex-pro'
                  ? `<span class="inline-flex items-center whitespace-nowrap shrink-0 gap-1 px-2.5 py-1 rounded-full bg-[#18181B]/85 backdrop-blur text-white text-xs font-semibold">
                ${renderIcon('Box', 12)} 3D
              </span>`
                  : ''
              }
            </div>
          </div>

          <!-- Clean Typographic Hierarchy -->
          <div class="p-5 flex flex-col gap-2">
            <span class="text-xs font-medium text-[#71717A] whitespace-nowrap truncate">${p.categoryLabel}</span>
            <h3 class="text-lg font-semibold tracking-[-0.015em] text-[#18181B] leading-snug">${p.name}</h3>
            <p class="text-sm text-[#52525B] leading-relaxed line-clamp-2">${p.shortBenefit}</p>
            <div class="flex items-center gap-1.5 text-xs font-medium text-[#52525B] pt-1 tabular-nums">
              <span class="text-[#CA8A04]">${renderIcon('Star', 14)}</span>
              <span class="font-semibold text-[#18181B]">${p.rating.toFixed(1)}</span>
              <span>(${p.reviewCount})</span>
            </div>
          </div>
        </div>

        <div class="px-5 pb-5 pt-3 border-t border-[#F4F4F5] flex flex-col gap-3">
          <div class="flex items-baseline justify-between gap-2 tabular-nums">
            <span class="text-xl font-bold text-[#18181B] leading-none">${formatBRL(p.price)}</span>
            <span class="text-[11px] text-[#71717A] whitespace-nowrap">6x de ${formatBRL(p.price / 6)}</span>
          </div>
          <div class="flex items-center gap-2 w-full">
            <button
              type="button"
              data-quick-add="${p.id}"
              aria-label="Adicionar ${p.name} ao carrinho"
              class="inline-flex items-center justify-center w-11 h-11 shrink-0 rounded-lg bg-[#F4F4F5] hover:bg-[#E4E4E7] text-[#18181B] transition-colors"
            >
              ${renderIcon('ShoppingBag', 18)}
            </button>
            <span class="flex-1 inline-flex items-center justify-center gap-1.5 h-11 px-4 rounded-lg bg-[#FCC44B] group-hover:bg-[#FFD270] text-[#18181B] text-sm font-semibold whitespace-nowrap transition-colors">
              <span>Ver produto</span>
              ${renderIcon('ArrowRight', 15)}
            </span>
          </div>
        </div>
      </article>
    `
    )
    .join('');

  // Whole card is clickable!
  grid.querySelectorAll<HTMLElement>('[data-card-product]').forEach((card) => {
    const open = () => {
      const prod = PRODUCTS.find((p) => p.id === card.dataset.cardProduct);
      if (prod) openProductView(prod, true);
    };
    card.addEventListener('click', open);
    card.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' || e.key === ' ') {
        e.preventDefault();
        open();
      }
    });
  });

  grid.querySelectorAll<HTMLButtonElement>('[data-quick-add]').forEach((btn) => {
    btn.addEventListener('click', (e) => {
      e.stopPropagation();
      const prod = PRODUCTS.find((p) => p.id === btn.dataset.quickAdd);
      if (!prod) return;
      addToCart(prod, prod.sizes ? 40 : undefined);
      btn.innerHTML = renderIcon('Check', 18);
      btn.classList.add('bg-[#DCFCE7]', 'text-[#14532D]');
      setTimeout(() => {
        btn.innerHTML = renderIcon('ShoppingBag', 18);
        btn.classList.remove('bg-[#DCFCE7]', 'text-[#14532D]');
      }, 1200);
    });
  });
}

function initFilters() {
  const chips = document.querySelectorAll<HTMLButtonElement>('.filter-chip');
  const setCat = (cat: 'todos' | ProductCategory) => {
    activeCategory = cat;
    chips.forEach((c) => {
      const active = c.dataset.cat === cat;
      c.setAttribute('aria-pressed', String(active));
      c.className = active
        ? 'filter-chip whitespace-nowrap shrink-0 h-11 px-5 rounded-full text-sm font-semibold bg-[#242424] text-white transition-colors'
        : 'filter-chip whitespace-nowrap shrink-0 h-11 px-5 rounded-full text-sm font-semibold bg-white border border-[#E4E4E7] text-[#18181B] hover:bg-[#F4F4F5] transition-colors';
    });
    renderProductsGrid();
  };

  chips.forEach((c) => c.addEventListener('click', () => setCat((c.dataset.cat as 'todos' | ProductCategory) || 'todos')));

  document.querySelectorAll<HTMLAnchorElement>('[data-filter-jump]').forEach((a) => {
    a.addEventListener('click', () => {
      if (currentProduct) closeProductView(true);
      setCat((a.dataset.filterJump as ProductCategory) || 'todos');
    });
  });

  // Custom accessible DYNO sort dropdown (zero native <select> double-arrow/clipping bugs)
  const sortDropdown = $('#sort-dropdown');
  const sortTrigger = $<HTMLButtonElement>('#sort-trigger');
  const sortTriggerLabel = $('#sort-trigger-label');
  const sortChevron = $('#sort-chevron');
  const sortMenu = $('#sort-menu');
  const sortOptions = Array.from(document.querySelectorAll<HTMLButtonElement>('.sort-option'));

  const closeSortMenu = () => {
    sortMenu?.classList.add('hidden');
    sortTrigger?.setAttribute('aria-expanded', 'false');
    sortChevron?.classList.remove('rotate-180');
  };

  sortTrigger?.addEventListener('click', (e) => {
    e.stopPropagation();
    const isOpen = !sortMenu?.classList.contains('hidden');
    if (isOpen) {
      closeSortMenu();
    } else {
      sortMenu?.classList.remove('hidden');
      sortTrigger.setAttribute('aria-expanded', 'true');
      sortChevron?.classList.add('rotate-180');
    }
  });

  sortOptions.forEach((opt) => {
    opt.addEventListener('click', () => {
      const val = (opt.dataset.sortVal as typeof activeSort) || 'rank';
      activeSort = val;
      if (sortTriggerLabel) sortTriggerLabel.textContent = opt.querySelector('span')?.textContent || 'Mais vendidos';
      sortOptions.forEach((o) => {
        const active = o === opt;
        o.setAttribute('aria-selected', String(active));
        o.className = active
          ? 'sort-option w-full px-4 py-2.5 text-left text-sm font-semibold text-[#18181B] bg-[#FAFAFA] hover:bg-[#F4F4F5] flex items-center justify-between'
          : 'sort-option w-full px-4 py-2.5 text-left text-sm font-medium text-[#52525B] hover:bg-[#F4F4F5] flex items-center justify-between';
        o.querySelector('.sort-check')?.classList.toggle('hidden', !active);
      });
      closeSortMenu();
      renderProductsGrid();
    });
  });

  document.addEventListener('click', (e) => {
    if (sortDropdown && !sortDropdown.contains(e.target as Node)) closeSortMenu();
  });
  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeSortMenu();
  });

  renderProductsGrid();
}

// ============================================================================
// 6. PRODUCT DETAIL VIEW (STUDIO PHOTO <-> EXPLODABLE 3D + HISTORY API)
// ============================================================================
function openProductView(product: Product, pushHistory = true) {
  if (!currentProduct) lastHomeScrollY = window.scrollY;
  currentProduct = product;
  selectedSize = product.sizes ? 40 : undefined;

  if (pushHistory) {
    window.history.pushState({ productId: product.id }, '', `?produto=${product.id}`);
  }

  const home = $('#home-view');
  const pdp = $('#product-view');
  const content = $('#product-view-content');
  const stickyPrice = $('#sticky-buy-price');
  const stickyName = $('#sticky-footer-name');
  const stickyCat = $('#sticky-footer-category');
  if (!home || !pdp || !content) return;

  home.classList.add('hidden');
  pdp.classList.remove('hidden');
  window.scrollTo({ top: 0, behavior: 'instant' as ScrollBehavior });
  updateNavbarTheme();

  if (stickyPrice) stickyPrice.textContent = formatBRL(product.price);
  if (stickyName) stickyName.textContent = product.name;
  if (stickyCat) stickyCat.textContent = product.categoryLabel;
  const pixPrice = formatBRL(product.price * 0.95);

  content.innerHTML = `
    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 lg:gap-12 items-start">
      <!-- Left: 4-Angle Studio Photo Gallery FIRST (zero scroll trap!) + Clean Black 3D Modal Trigger -->
      <div class="lg:col-span-7 flex flex-col gap-4">
        <div class="relative rounded-2xl bg-[#141416] overflow-hidden aspect-[4/3] tablet:h-[480px] desktop:h-[520px] w-full">
          <img
            id="pdp-studio-photo"
            src="${product.gallery[0] || product.studioImage}"
            alt="${product.name} — foto de estúdio ângulo 1"
            class="w-full h-full object-cover transition-opacity duration-200"
          />
          <div class="absolute bottom-4 left-4 right-4 flex items-center justify-between gap-3">
            <span class="hidden sm:inline-flex px-3 py-1.5 rounded-full bg-[#18181B]/80 backdrop-blur border border-white/10 text-xs font-medium text-[#D4D4D8]">
              Foto de estúdio oficial
            </span>
            ${
              product.id === 'dyno-apex-pro'
                ? `<button
              type="button"
              id="btn-open-3d-modal"
              class="ml-auto inline-flex items-center gap-2 h-11 px-5 rounded-xl bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] text-sm font-semibold shadow-lg transition-colors"
            >
              ${renderIcon('Box', 16)}
              <span>Ver em 3D (360°)</span>
            </button>`
                : ''
            }
          </div>
        </div>

        <!-- 4-Angle Studio Thumbnails -->
        <div id="pdp-gallery-thumbs" class="grid grid-cols-4 gap-3" role="group" aria-label="Ângulos do produto">
          ${product.gallery
            .map(
              (imgUrl, idx) => `
            <button
              type="button"
              data-gallery-src="${imgUrl}"
              data-gallery-idx="${idx}"
              aria-label="Ver ângulo ${idx + 1} de ${product.name}"
              aria-pressed="${idx === 0}"
              class="pdp-thumb relative aspect-[4/3] rounded-xl overflow-hidden bg-[#141416] border-2 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B] ${
                idx === 0 ? 'border-[#FCC44B]' : 'border-transparent opacity-75 hover:opacity-100'
              }"
            >
              <img src="${imgUrl}" alt="${product.name} ângulo ${idx + 1}" class="w-full h-full object-cover" loading="lazy" />
            </button>
          `
            )
            .join('')}
        </div>

        <!-- Key Engineering Highlights -->
        <div class="grid grid-cols-1 sm:grid-cols-3 gap-3 text-left">
          ${product.layers
            .slice(0, 3)
            .map(
              (l) => `
            <div class="p-4 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7]">
              <strong class="text-xs font-semibold text-[#18181B]">${l.part}</strong>
              <p class="text-xs text-[#52525B] mt-1 leading-relaxed">${l.detail}</p>
            </div>
          `
            )
            .join('')}
        </div>
      </div>

      <!-- Right: Clean Amazon-Style Buy Box -->
      <aside class="lg:col-span-5 bg-[#FAFAFA] border border-[#E4E4E7] rounded-2xl p-5 tablet:p-8 flex flex-col gap-5 text-left">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <span class="inline-flex items-center whitespace-nowrap shrink-0 gap-1.5 px-2.5 py-1 rounded-full bg-[#DCFCE7] text-[#14532D] border border-[#BBF7D0] text-xs font-semibold">
            ${renderIcon('Check', 12)} Em estoque · Envio imediato
          </span>
          <span class="inline-flex items-center whitespace-nowrap shrink-0 px-2.5 py-1 rounded-full bg-[#FEF3C7] text-[#92400E] text-xs font-semibold tabular-nums">
            #${product.rank} Mais vendido
          </span>
        </div>

        <div class="flex flex-col gap-1.5">
          <h1 class="text-[28px] tablet:text-[32px] font-bold tracking-[-0.02em] leading-tight text-[#18181B]">${product.name}</h1>
          <p class="text-sm tablet:text-[15px] text-[#52525B] leading-relaxed">${product.shortBenefit}</p>
          <div class="flex items-center gap-1.5 text-sm font-medium text-[#52525B] pt-1 tabular-nums">
            <span class="text-[#CA8A04]">${renderIcon('Star', 15)}</span>
            <strong class="text-[#18181B]">${product.rating.toFixed(1)}</strong>
            <span>· ${product.reviewCount} avaliações verificadas</span>
          </div>
        </div>

        <div class="flex flex-col gap-1 py-3 border-y border-[#E4E4E7] tabular-nums">
          <span class="text-3xl tablet:text-4xl font-bold text-[#18181B]">${formatBRL(product.price)}</span>
          <span class="text-sm text-[#52525B]">ou <strong>6x de ${formatBRL(product.price / 6)}</strong> sem juros</span>
          <span class="text-xs font-semibold text-[#16A34A]">${pixPrice} no Pix (5% off)</span>
        </div>

        <div class="flex flex-col gap-3">
          ${product.spectra
            .map(
              (s) => `
            <div class="flex flex-col gap-1">
              <div class="flex items-center justify-between text-xs">
                <span class="font-semibold text-[#18181B]">${s.label}</span>
                <span class="font-medium text-[#52525B] tabular-nums">${s.valueText}</span>
              </div>
              <div class="grid grid-cols-5 gap-1">
                ${[1, 2, 3, 4, 5]
                  .map((n) => `<span class="h-1.5 rounded-full ${n <= s.level ? 'bg-[#FCC44B]' : 'bg-[#E4E4E7]'}"></span>`)
                  .join('')}
              </div>
            </div>
          `
            )
            .join('')}
        </div>

        ${
          product.sizes
            ? `
          <div class="flex flex-col gap-3">
            <div class="flex items-center justify-between">
              <span class="text-sm font-semibold text-[#18181B]">Tamanho (BR)</span>
              <button type="button" id="btn-open-size-guide" class="inline-flex items-center gap-1.5 text-xs font-semibold text-[#242424] hover:underline underline-offset-4">
                ${renderIcon('Ruler', 14)}
                <span>Guia de numeração BR / EU / US</span>
              </button>
            </div>
            <div id="pdp-sizes" class="flex flex-wrap gap-2">
              ${product.sizes
                .map((sz) => {
                  const unavail = product.unavailableSizes?.includes(sz);
                  const active = sz === selectedSize;
                  return `
                    <button
                      type="button"
                      data-size="${sz}"
                      ${unavail ? 'disabled' : ''}
                      aria-pressed="${active}"
                      class="size-pill w-[52px] h-12 rounded-lg text-sm font-semibold tabular-nums transition-colors ${
                        unavail
                          ? 'bg-[#F4F4F5] text-[#A1A1AA] line-through cursor-not-allowed'
                          : active
                          ? 'bg-[#FCC44B] text-[#18181B]'
                          : 'bg-white border border-[#D4D4D8] text-[#18181B] hover:border-[#242424]'
                      }"
                    >${sz}</button>
                  `;
                })
                .join('')}
            </div>
            ${product.stretchNote ? `<p class="text-xs text-[#52525B]">${product.stretchNote}</p>` : ''}
          </div>
        `
            : ''
        }

        <div id="pdp-buy-actions" class="flex flex-col gap-3 pt-1">
          <button type="button" id="btn-pdp-add" class="w-full h-12 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] active:bg-[#E5AC32] text-[#18181B] font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-colors">
            ${renderIcon('ShoppingBag', 18)}
            <span>Adicionar ao carrinho</span>
          </button>
          <button type="button" id="btn-pdp-buy-now" class="w-full h-12 rounded-lg bg-[#242424] hover:bg-[#323236] text-white font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-colors">
            <span>Comprar agora</span>
            ${renderIcon('ArrowRight', 18)}
          </button>
        </div>

        <div class="flex flex-col gap-2 pt-2 text-xs text-[#52525B]">
          <div class="flex items-center gap-2">${renderIcon('Truck', 15)} <span><strong>Frete grátis</strong> acima de R$ 399 para todo o Brasil</span></div>
          <div class="flex items-center gap-2">${renderIcon('ShieldCheck', 15)} <span>Provou apenas indoor? <strong>Primeira troca grátis</strong></span></div>
        </div>
      </aside>
    </div>

    <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 mt-14 pt-10 border-t border-[#E4E4E7] text-left">
      <div class="lg:col-span-7 flex flex-col gap-6">
        <div class="flex flex-col gap-3">
          <h2 class="text-2xl font-bold tracking-[-0.015em] text-[#18181B]">Sobre este equipamento</h2>
          <p class="text-base text-[#52525B] leading-relaxed max-w-[68ch]">${product.description}</p>
        </div>

        <details class="rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] px-6 py-5 group">
          <summary class="flex items-center justify-between cursor-pointer list-none text-base font-semibold text-[#18181B]">
            <span>Especificações técnicas completas</span>
            <span class="text-[#52525B] group-open:rotate-180 transition-transform">${renderIcon('ChevronDown', 20)}</span>
          </summary>
          <dl class="mt-4 pt-4 border-t border-[#E4E4E7] grid grid-cols-1 sm:grid-cols-2 gap-4 text-sm">
            ${product.techSpecs
              .map(([k, v]) => `<div><dt class="text-xs font-semibold text-[#71717A]">${k}</dt><dd class="text-[#18181B] font-medium mt-0.5">${v}</dd></div>`)
              .join('')}
          </dl>
        </details>
      </div>

      <div class="lg:col-span-5 flex flex-col gap-4">
        <h2 class="text-xl font-bold text-[#18181B]">Avaliações de escaladores</h2>
        ${product.reviews
          .map(
            (r) => `
          <div class="p-5 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-2">
            <div class="flex items-center justify-between">
              <strong class="text-sm text-[#18181B]">${r.author} <span class="font-normal text-[#71717A]">· ${r.grade}</span></strong>
              <span class="text-xs text-[#71717A]">${r.date}</span>
            </div>
            <p class="text-sm text-[#52525B] leading-relaxed">${r.comment}</p>
          </div>
        `
          )
          .join('')}
      </div>
    </div>
  `;

  if (activeViewer) {
    activeViewer.dispose();
    activeViewer = null;
  }

  // 4-Angle Studio Gallery switcher + horizontal touch swipe support
  const mainPhoto = $<HTMLImageElement>('#pdp-studio-photo');
  const thumbs = Array.from(content.querySelectorAll<HTMLButtonElement>('.pdp-thumb'));
  let activeGalleryIdx = 0;

  const selectGalleryAngle = (idx: number) => {
    const safeIdx = ((idx % thumbs.length) + thumbs.length) % thumbs.length;
    activeGalleryIdx = safeIdx;
    const thumb = thumbs[safeIdx];
    const src = thumb?.dataset.gallerySrc;
    if (mainPhoto && src) {
      mainPhoto.src = src;
      mainPhoto.alt = `${product.name} — foto de estúdio ângulo ${safeIdx + 1}`;
    }
    thumbs.forEach((other, i) => {
      const active = i === safeIdx;
      other.setAttribute('aria-pressed', String(active));
      other.className = active
        ? 'pdp-thumb relative aspect-[4/3] rounded-xl overflow-hidden bg-[#141416] border-2 border-[#FCC44B] transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B]'
        : 'pdp-thumb relative aspect-[4/3] rounded-xl overflow-hidden bg-[#141416] border-2 border-transparent opacity-75 hover:opacity-100 transition-all focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B]';
    });
  };

  thumbs.forEach((thumb) => {
    thumb.addEventListener('click', () => selectGalleryAngle(Number(thumb.dataset.galleryIdx || '0')));
  });

  if (mainPhoto?.parentElement) {
    let sx = 0;
    let sy = 0;
    mainPhoto.parentElement.addEventListener('touchstart', (e) => {
      sx = e.touches[0].clientX;
      sy = e.touches[0].clientY;
    }, { passive: true });
    mainPhoto.parentElement.addEventListener('touchend', (e) => {
      const dx = e.changedTouches[0].clientX - sx;
      const dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.2) {
        selectGalleryAngle(dx < 0 ? activeGalleryIdx + 1 : activeGalleryIdx - 1);
      }
    }, { passive: true });
  }

  // Open Dedicated Black 3D Inspection Modal on click (zero page scroll-trap!)
  $('#btn-open-3d-modal')?.addEventListener('click', () => openProduct3DModal(product));

  const goBackToStore = () => {
    if (window.history.state?.productId) window.history.back();
    else closeProductView(true);
  };
  const bindOnce = (el: HTMLElement | null, fn: (e: Event) => void) => {
    if (!el) return;
    el.onclick = fn;
  };
  bindOnce($('#btn-back-home-float'), goBackToStore);
  bindOnce($('#btn-back-home-mobile'), goBackToStore);

  content.querySelectorAll<HTMLButtonElement>('.size-pill').forEach((btn) => {
    btn.addEventListener('click', () => {
      selectedSize = Number(btn.dataset.size);
      content.querySelectorAll<HTMLButtonElement>('.size-pill').forEach((other) => {
        if (other.disabled) return;
        const active = Number(other.dataset.size) === selectedSize;
        other.setAttribute('aria-pressed', String(active));
        other.className = active
          ? 'size-pill w-[52px] h-12 rounded-lg text-sm font-semibold tabular-nums bg-[#FCC44B] text-[#18181B]'
          : 'size-pill w-[52px] h-12 rounded-lg text-sm font-semibold tabular-nums bg-white border border-[#D4D4D8] text-[#18181B] hover:border-[#242424]';
      });
    });
  });

  $('#btn-open-size-guide')?.addEventListener('click', openSizeGuideModal);

  const handleAdd = (triggerBtn?: HTMLButtonElement | null) => {
    addToCart(product, selectedSize);
    pdpAddedToCart = true;
    updatePdpStickyFooter();
    if (triggerBtn) {
      const original = triggerBtn.innerHTML;
      triggerBtn.innerHTML = `${renderIcon('Check', 18)} <span>Adicionado ao carrinho</span>`;
      setTimeout(() => (triggerBtn.innerHTML = original), 1400);
    }
  };
  const handleBuyNow = () => {
    if (cart.length === 0) addToCart(product, selectedSize);
    openCartOverlay(true);
  };
  $('#btn-pdp-add')?.addEventListener('click', (e) => handleAdd(e.currentTarget as HTMLButtonElement));
  $('#btn-pdp-buy-now')?.addEventListener('click', handleBuyNow);
  bindOnce($('#sticky-add-btn'), (e) => handleAdd(e.currentTarget as HTMLButtonElement));
  bindOnce($('#sticky-buy-btn'), handleBuyNow);

  // Smart PDP Sticky Footer observer:
  // Visible ONLY when the Buy Box CTAs are out of view OR after the user clicks "Adicionar ao carrinho"
  if (pdpBuyObserver) {
    pdpBuyObserver.disconnect();
    pdpBuyObserver = null;
  }
  pdpAddedToCart = false;
  const buyActionsEl = $('#pdp-buy-actions');
  if (buyActionsEl) {
    const rect = buyActionsEl.getBoundingClientRect();
    pdpBuyActionsVisible = rect.top < window.innerHeight && rect.bottom > 0;
    updatePdpStickyFooter();
    pdpBuyObserver = new IntersectionObserver(
      (entries) => {
        pdpBuyActionsVisible = entries[0]?.isIntersecting ?? false;
        updatePdpStickyFooter();
      },
      { threshold: 0.1 }
    );
    pdpBuyObserver.observe(buyActionsEl);
  }
}

function updatePdpStickyFooter() {
  const footer = $('#pdp-sticky-footer');
  if (!footer || !currentProduct) return;

  const shouldShow = !pdpBuyActionsVisible || pdpAddedToCart;
  footer.classList.toggle('translate-y-0', shouldShow);
  footer.classList.toggle('opacity-100', shouldShow);
  footer.classList.toggle('pointer-events-auto', shouldShow);
  footer.classList.toggle('translate-y-full', !shouldShow);
  footer.classList.toggle('opacity-0', !shouldShow);
  footer.classList.toggle('pointer-events-none', !shouldShow);
  footer.setAttribute('aria-hidden', String(!shouldShow));

  const labelEl = $('#sticky-price-label');
  const priceEl = $('#sticky-buy-price');
  if (pdpAddedToCart && cart.length > 0) {
    const totalQty = cart.reduce((a, b) => a + b.qty, 0);
    const cartSubtotal = cart.reduce((a, b) => a + b.product.price * b.qty, 0);
    if (labelEl) labelEl.textContent = `Sacola (${totalQty} ${totalQty === 1 ? 'item' : 'itens'})`;
    if (priceEl) priceEl.textContent = formatBRL(cartSubtotal);
  } else {
    if (labelEl) labelEl.textContent = 'À vista ou 6x';
    if (priceEl) priceEl.textContent = formatBRL(currentProduct.price);
  }
}

function closeProductView(updateUrl = false, restoreScroll = true) {
  if (activeViewer) {
    activeViewer.dispose();
    activeViewer = null;
  }
  if (pdpBuyObserver) {
    pdpBuyObserver.disconnect();
    pdpBuyObserver = null;
  }
  pdpAddedToCart = false;
  currentProduct = null;
  $('#product-view')?.classList.add('hidden');
  $('#home-view')?.classList.remove('hidden');
  if (updateUrl && window.location.search.includes('produto=')) {
    window.history.replaceState({}, '', window.location.pathname);
  }
  if (restoreScroll) {
    window.scrollTo({ top: lastHomeScrollY, behavior: 'instant' as ScrollBehavior });
  }
  updateNavbarTheme();
}

// Browser Back / Forward support!
window.addEventListener('popstate', (e) => {
  const pid = e.state?.productId || new URLSearchParams(window.location.search).get('produto');
  if (pid) {
    const prod = PRODUCTS.find((p) => p.id === pid);
    if (prod) {
      openProductView(prod, false);
      return;
    }
  }
  if (currentProduct) closeProductView(false);
});

// ============================================================================
// 7. CART, CHECKOUT, SIZE GUIDE & MOBILE MENU
// ============================================================================
function addToCart(product: Product, size?: number) {
  const existing = cart.find((i) => i.product.id === product.id && i.size === size);
  if (existing) existing.qty += 1;
  else cart.push({ product, size, qty: 1 });
  updateCartBadge();
  announce(`${product.name} adicionado ao carrinho.`);
}

function updateCartBadge() {
  const totalQty = cart.reduce((acc, i) => acc + i.qty, 0);
  const badge = $('#cart-badge-count');
  if (badge) {
    badge.textContent = String(totalQty);
    badge.style.transform = 'scale(1.25)';
    setTimeout(() => (badge.style.transform = 'scale(1)'), 180);
  }
}

function openModalShell(html: string, placement: 'right' | 'center' | 'bottom' | 'full' = 'right') {
  const root = $('#modal-root');
  const slot = $('#modal-slot');
  if (!root || !slot) return;

  const responsivePlacement = placement === 'full' ? 'full' : isMobileOrTablet() ? 'bottom' : placement;
  slot.className =
    responsivePlacement === 'full'
      ? 'relative z-10 w-full h-full pointer-events-none flex items-stretch justify-center'
      : responsivePlacement === 'bottom'
      ? 'relative z-10 w-full h-full pointer-events-none flex items-end justify-center'
      : responsivePlacement === 'center'
      ? 'relative z-10 w-full h-full pointer-events-none flex items-center justify-center p-4'
      : 'relative z-10 w-full h-full pointer-events-none flex items-stretch justify-end';

  slot.innerHTML = html;
  root.classList.remove('hidden');
  root.setAttribute('aria-hidden', 'false');
  document.body.style.overflow = 'hidden';

  slot.querySelectorAll('[data-close-modal]').forEach((b) => b.addEventListener('click', closeModal));
}

function closeModal() {
  if (activeViewer) {
    activeViewer.dispose();
    activeViewer = null;
  }
  const root = $('#modal-root');
  if (!root) return;
  root.classList.add('hidden');
  root.setAttribute('aria-hidden', 'true');
  document.body.style.overflow = '';
}

function openProduct3DModal(product: Product) {
  openModalShell(
    `
    <div role="dialog" aria-label="Modelo 3D interativo ${product.name}" class="pointer-events-auto w-full h-full max-w-[1280px] max-h-[92svh] m-auto bg-[#0D0D0F] text-white rounded-none tablet:rounded-2xl border border-white/10 flex flex-col overflow-hidden shadow-2xl">
      <div class="px-5 py-4 border-b border-white/10 flex items-center justify-between gap-4">
        <div class="text-left">
          <h2 class="text-base tablet:text-lg font-bold text-white">${product.name} · Visualização 3D</h2>
          <p class="text-xs text-[#A1A1AA]">Arraste para girar 360° · Scroll ou pinça para zoom</p>
        </div>
        <button type="button" data-close-modal aria-label="Fechar visualização 3D" class="w-10 h-10 rounded-lg bg-white/10 hover:bg-white/20 text-white inline-flex items-center justify-center transition-colors">
          ${renderIcon('X', 20)}
        </button>
      </div>

      <div id="modal-3d-canvas" class="relative flex-1 w-full bg-[#0D0D0F] min-h-[340px]"></div>

      <div class="px-5 py-4 border-t border-white/10 bg-[#141416] flex flex-wrap items-center justify-between gap-4">
        <span class="text-xs text-[#A1A1AA]">Modelo 3D oficial com textura de estúdio em alta definição</span>
        <div class="flex items-center gap-2">
          <button type="button" id="modal-3d-rotate" class="h-10 px-4 rounded-lg bg-white/10 hover:bg-white/20 text-xs font-semibold text-white transition-colors">Pausar rotação</button>
          <button type="button" id="modal-3d-reset" class="h-10 px-4 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-xs font-semibold text-[#18181B] transition-colors">Resetar</button>
        </div>
      </div>
    </div>
  `,
    'center'
  );

  const canvasHost = $('#modal-3d-canvas');
  if (canvasHost) {
    if (activeViewer) activeViewer.dispose();
    if (product.spin360Frames && product.spin360Frames.length > 0) {
      activeViewer = mountTurntable360({
        container: canvasHost,
        frames: product.spin360Frames,
        alt: `${product.name} — visualização 360° HD em estúdio`,
      });
    } else {
      activeViewer = mountProductViewer3D(canvasHost, product.model3D);
    }
  }

  $('#modal-3d-reset')?.addEventListener('click', () => {
    activeViewer?.resetView();
  });

  $('#modal-3d-rotate')?.addEventListener('click', (e) => {
    const rotating = activeViewer?.toggleAutoRotate();
    (e.currentTarget as HTMLButtonElement).textContent = rotating ? 'Pausar rotação' : 'Girar 360°';
  });
}

function goToHomeTop() {
  closeModal();
  const wasOnProduct = Boolean(currentProduct);
  if (wasOnProduct) {
    closeProductView(true, false);
  }
  if (window.location.hash || window.location.search) {
    window.history.replaceState({}, '', window.location.pathname);
  }
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  window.scrollTo({
    top: 0,
    behavior: (wasOnProduct || reducedMotion ? 'instant' : 'smooth') as ScrollBehavior,
  });
  updateNavbarTheme();
}

function openCartOverlay(startCheckout = false) {
  checkoutStep = 1;
  renderCartContent(startCheckout);
}

function renderCartContent(isCheckout: boolean) {
  const subtotal = cart.reduce((s, i) => s + i.product.price * i.qty, 0);
  const totalQty = cart.reduce((a, b) => a + b.qty, 0);
  const freeStandard = subtotal >= 399 || subtotal === 0;
  const standardCost = freeStandard ? 0 : 29;
  const expressCost = freeStandard ? 19.9 : 39.9;
  const shipping = isCheckout
    ? checkoutShippingMethod === 'express'
      ? expressCost
      : standardCost
    : standardCost;
  const baseTotal = subtotal + shipping;
  const isPix = isCheckout && checkoutStep === 2 && checkoutPaymentMethod === 'pix';
  const pixDiscount = isPix ? baseTotal * 0.05 : 0;
  const finalTotal = baseTotal - pixDiscount;
  const mobile = isMobileOrTablet();

  // Checkout is ALWAYS a Full-Screen Modal (never a bottom sticky sheet!)
  const panelCls = isCheckout
    ? 'pointer-events-auto w-full h-[100svh] overflow-y-auto bg-white p-5 tablet:p-10 flex flex-col text-left'
    : mobile
    ? 'pointer-events-auto sheet-panel w-full max-h-[90svh] overflow-y-auto bg-white rounded-t-[24px] p-5 pt-3 flex flex-col gap-5 text-left shadow-2xl'
    : 'pointer-events-auto sheet-panel w-full max-w-[440px] h-full overflow-y-auto bg-white p-6 flex flex-col justify-between gap-6 text-left shadow-2xl border-l border-[#E4E4E7]';

  const summaryColumnHtml = `
    <aside class="lg:col-span-5">
      <div class="lg:sticky lg:top-6 rounded-2xl bg-[#FAFAFA] border border-[#E4E4E7] p-5 tablet:p-6 flex flex-col gap-5 text-left">
        <div class="flex items-center justify-between border-b border-[#E4E4E7] pb-3">
          <h3 class="text-base font-bold text-[#18181B]">Resumo do pedido</h3>
          <span class="text-xs font-semibold text-[#71717A] tabular-nums">${totalQty} ${totalQty === 1 ? 'item' : 'itens'}</span>
        </div>

        <div class="flex flex-col gap-3 max-h-[300px] overflow-y-auto pr-1">
          ${cart
            .map(
              (item) => `
            <div class="flex items-start gap-3 pb-3 border-b border-[#E4E4E7]/70 last:border-b-0 last:pb-0">
              <div class="w-16 h-16 rounded-xl bg-[#141416] overflow-hidden shrink-0 border border-[#E4E4E7]">
                <img src="${item.product.gallery[0]}" alt="${item.product.name}" class="w-full h-full object-cover" />
              </div>
              <div class="flex-1 min-w-0 flex flex-col gap-0.5">
                <strong class="text-sm font-semibold text-[#18181B] leading-snug">${item.product.name}</strong>
                <span class="text-xs text-[#71717A]">${item.product.categoryLabel}${item.size ? ` · Tam. ${item.size} BR` : ''}</span>
                <div class="flex items-center justify-between pt-1 text-xs tabular-nums">
                  <span class="text-[#52525B]">Qtd: ${item.qty}</span>
                  <strong class="text-sm text-[#18181B]">${formatBRL(item.product.price * item.qty)}</strong>
                </div>
              </div>
            </div>
          `
            )
            .join('')}
        </div>

        <div class="flex flex-col gap-2.5 pt-3 border-t border-[#E4E4E7] text-sm tabular-nums">
          <div class="flex justify-between text-[#52525B]">
            <span>Produtos (${totalQty})</span>
            <span>${formatBRL(subtotal)}</span>
          </div>
          <div class="flex justify-between text-[#52525B]">
            <span>Taxa de entrega (${checkoutShippingMethod === 'express' ? 'Expressa' : 'Padrão'})</span>
            <span class="${shipping === 0 ? 'text-[#16A34A] font-semibold' : ''}">${shipping === 0 ? 'Grátis' : formatBRL(shipping)}</span>
          </div>
          ${
            isPix
              ? `<div class="flex justify-between text-[#16A34A] font-semibold">
                  <span>Desconto Pix (5%)</span>
                  <span>- ${formatBRL(pixDiscount)}</span>
                </div>`
              : ''
          }
          <div class="flex justify-between items-baseline font-bold text-lg text-[#18181B] pt-3 border-t border-[#E4E4E7]">
            <span>Total</span>
            <span>${formatBRL(finalTotal)}</span>
          </div>
          ${
            checkoutStep === 2 && checkoutPaymentMethod === 'card'
              ? `<p class="text-xs text-[#71717A] text-right">ou ${checkoutInstallments}x de ${formatBRL(finalTotal / checkoutInstallments)} sem juros</p>`
              : ''
          }
        </div>

        <div class="pt-2 border-t border-[#E4E4E7] flex flex-col gap-2 text-xs text-[#52525B]">
          <div class="flex items-center gap-2">${renderIcon('ShieldCheck', 14)} <span>Pagamento criptografado · Primeira troca grátis</span></div>
          <div class="flex items-center gap-2">${renderIcon('Truck', 14)} <span>Envio rastreado para todo o Brasil</span></div>
        </div>
      </div>
    </aside>
  `;

  let bodyHtml = '';
  if (isCheckout && checkoutStep === 3) {
    bodyHtml = `
      <div class="flex flex-wrap items-center gap-2 text-xs font-semibold">
        <span class="whitespace-nowrap px-3 py-1 rounded-full bg-[#242424] text-white">1. Entrega</span>
        <span class="whitespace-nowrap px-3 py-1 rounded-full bg-[#242424] text-white">2. Pagamento</span>
        <span class="whitespace-nowrap px-3 py-1 rounded-full bg-[#16A34A] text-white">3. Confirmado</span>
      </div>
      <div class="py-12 tablet:py-16 max-w-[520px] mx-auto w-full flex flex-col items-center text-center gap-6">
        <div class="dyno-confirm-stage w-28 h-28">
          <div class="dyno-confirm-rotor">
            <div class="dyno-confirm-face bg-[#E4E4E7] border border-[#D4D4D8] shadow-inner">
              <img src="/images/dyno-logo-dn-bw-light.svg" alt="DYNO." class="w-16 h-16 object-contain select-none" />
            </div>
            <div class="dyno-confirm-face dyno-confirm-back bg-[#16A34A] shadow-[0_14px_36px_rgba(22,163,74,0.35)]">
              <svg width="52" height="52" viewBox="0 0 52 52" fill="none" aria-hidden="true">
                <path class="dyno-check-path" d="M13 27.5L22 36.5L39 17.5" stroke="#FFFFFF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" />
              </svg>
            </div>
          </div>
        </div>

        <div class="dyno-confirm-copy flex flex-col items-center gap-2.5">
          <span class="inline-flex items-center px-3 py-1 rounded-full bg-[#F4F4F5] text-[#52525B] text-xs font-semibold tabular-nums">
            Pedido #${lastOrderNumber}
          </span>
          <h3 class="text-2xl tablet:text-3xl font-bold tracking-[-0.02em] text-[#18181B]">
            Sua compra foi confirmada
          </h3>
          <p class="text-sm tablet:text-base text-[#52525B] max-w-[400px] leading-relaxed">
            Acompanhe sua compra através do seu e-mail${checkoutDeliveryData.email ? ` (<strong class="text-[#18181B] font-semibold">${checkoutDeliveryData.email}</strong>)` : ''}.
          </p>
          <button
            type="button"
            id="btn-confirm-home"
            class="mt-4 h-12 px-8 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] active:bg-[#E5AC32] text-[#18181B] font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B]"
          >
            <span>Voltar para a home</span>
          </button>
        </div>
      </div>
    `;
  } else if (cart.length === 0) {
    bodyHtml = `
      <div class="py-12 flex flex-col items-center text-center gap-3">
        <div class="w-12 h-12 rounded-full bg-[#F4F4F5] flex items-center justify-center text-[#52525B]">${renderIcon('ShoppingBag', 22)}</div>
        <strong class="text-base text-[#18181B]">Seu carrinho está vazio</strong>
        <p class="text-sm text-[#52525B] max-w-[260px]">Explore nossas sapatilhas, hangboards e fingerboards.</p>
      </div>
    `;
  } else if (!isCheckout) {
    bodyHtml = `
      <div class="flex flex-col gap-3">
        ${cart
          .map(
            (item, idx) => `
          <div class="p-3.5 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex items-center justify-between gap-3">
            <div class="flex flex-col gap-0.5">
              <strong class="text-sm text-[#18181B]">${item.product.name}</strong>
              ${item.size ? `<span class="text-xs text-[#71717A]">Tamanho ${item.size} BR</span>` : ''}
              <span class="text-sm font-bold text-[#18181B] mt-1 tabular-nums">${formatBRL(item.product.price * item.qty)}</span>
            </div>
            <div class="flex items-center gap-2">
              <button type="button" data-qty-dec="${idx}" aria-label="Diminuir" class="w-9 h-9 rounded-full bg-white border border-[#D4D4D8] inline-flex items-center justify-center">${renderIcon('Minus', 14)}</button>
              <span class="min-w-[20px] text-center text-sm font-semibold tabular-nums">${item.qty}</span>
              <button type="button" data-qty-inc="${idx}" aria-label="Aumentar" class="w-9 h-9 rounded-full bg-white border border-[#D4D4D8] inline-flex items-center justify-center">${renderIcon('Plus', 14)}</button>
            </div>
          </div>
        `
          )
          .join('')}
      </div>
      <div class="p-4 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-2 text-sm tabular-nums">
        <div class="flex justify-between text-[#52525B]"><span>Subtotal</span><span>${formatBRL(subtotal)}</span></div>
        <div class="flex justify-between text-[#52525B]"><span>Frete</span><span class="${freeStandard ? 'text-[#16A34A] font-semibold' : ''}">${freeStandard ? 'Grátis' : formatBRL(standardCost)}</span></div>
        <div class="flex justify-between font-bold text-base text-[#18181B] pt-2 border-t border-[#E4E4E7]"><span>Total</span><span>${formatBRL(subtotal + standardCost)}</span></div>
      </div>
      <button type="button" id="btn-go-checkout" class="w-full h-12 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] font-semibold text-[15px] inline-flex items-center justify-center gap-2">
        <span>Finalizar compra</span>
        ${renderIcon('ArrowRight', 18)}
      </button>
    `;
  } else {
    const leftStepHtml =
      checkoutStep === 1
        ? `
        <form id="checkout-step-1" class="flex flex-col gap-5">
          <div class="flex flex-col gap-4 p-5 rounded-2xl border border-[#E4E4E7] bg-white">
            <h3 class="text-base font-bold text-[#18181B]">Endereço de entrega</h3>
            <div class="grid grid-cols-1 tablet:grid-cols-2 gap-4">
              <div class="flex flex-col gap-1.5">
                <label class="text-xs font-medium text-[#18181B]" for="chk-name">Nome completo</label>
                <input id="chk-name" required type="text" value="${checkoutDeliveryData.name}" placeholder="Seu nome completo" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm focus:outline-none focus:border-[#FCC44B]" />
              </div>
              <div class="flex flex-col gap-1.5">
                <label class="text-xs font-medium text-[#18181B]" for="chk-email">E-mail para acompanhamento</label>
                <input id="chk-email" required type="email" value="${checkoutDeliveryData.email}" placeholder="voce@email.com" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm focus:outline-none focus:border-[#FCC44B]" />
              </div>
            </div>
            <div class="grid grid-cols-1 tablet:grid-cols-3 gap-4">
              <div class="flex flex-col gap-1.5">
                <label class="text-xs font-medium text-[#18181B]" for="chk-cep">CEP</label>
                <input id="chk-cep" required type="text" value="${checkoutDeliveryData.cep}" placeholder="01310-100" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm focus:outline-none focus:border-[#FCC44B]" />
              </div>
              <div class="tablet:col-span-2 flex flex-col gap-1.5">
                <label class="text-xs font-medium text-[#18181B]" for="chk-address">Endereço</label>
                <input id="chk-address" required type="text" value="${checkoutDeliveryData.address}" placeholder="Rua, número e bairro" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm focus:outline-none focus:border-[#FCC44B]" />
              </div>
            </div>
            <div class="flex flex-col gap-1.5">
              <label class="text-xs font-medium text-[#18181B]" for="chk-complement">Complemento (opcional)</label>
              <input id="chk-complement" type="text" value="${checkoutDeliveryData.complement}" placeholder="Apartamento, bloco ou ponto de referência" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm focus:outline-none focus:border-[#FCC44B]" />
            </div>
          </div>

          <div class="flex flex-col gap-3 p-5 rounded-2xl border border-[#E4E4E7] bg-white">
            <h3 class="text-base font-bold text-[#18181B]">Taxas e opções de entrega</h3>
            <label class="flex items-center justify-between gap-3 p-3.5 rounded-xl border-2 cursor-pointer transition-colors ${checkoutShippingMethod === 'standard' ? 'border-[#242424] bg-[#FAFAFA]' : 'border-[#E4E4E7] hover:border-[#A1A1AA]'}">
              <div class="flex items-center gap-3">
                <input type="radio" name="shipping-method" value="standard" ${checkoutShippingMethod === 'standard' ? 'checked' : ''} class="accent-[#242424] w-4 h-4" />
                <div class="flex flex-col">
                  <span class="text-sm font-semibold text-[#18181B]">Entrega Padrão</span>
                  <span class="text-xs text-[#71717A]">Receba em 4 a 6 dias úteis</span>
                </div>
              </div>
              <span class="text-sm font-bold tabular-nums ${standardCost === 0 ? 'text-[#16A34A]' : 'text-[#18181B]'}">${standardCost === 0 ? 'Grátis' : formatBRL(standardCost)}</span>
            </label>
            <label class="flex items-center justify-between gap-3 p-3.5 rounded-xl border-2 cursor-pointer transition-colors ${checkoutShippingMethod === 'express' ? 'border-[#242424] bg-[#FAFAFA]' : 'border-[#E4E4E7] hover:border-[#A1A1AA]'}">
              <div class="flex items-center gap-3">
                <input type="radio" name="shipping-method" value="express" ${checkoutShippingMethod === 'express' ? 'checked' : ''} class="accent-[#242424] w-4 h-4" />
                <div class="flex flex-col">
                  <span class="text-sm font-semibold text-[#18181B]">Entrega Expressa DYNO.</span>
                  <span class="text-xs text-[#71717A]">Receba em 1 a 2 dias úteis com prioridade</span>
                </div>
              </div>
              <span class="text-sm font-bold tabular-nums text-[#18181B]">${formatBRL(expressCost)}</span>
            </label>
          </div>

          <button type="submit" class="w-full h-12 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-colors">
            <span>Continuar para pagamento</span>
            ${renderIcon('ArrowRight', 18)}
          </button>
        </form>
      `
        : `
        <form id="checkout-step-2" class="flex flex-col gap-5">
          <div class="flex items-center justify-between">
            <h3 class="text-base font-bold text-[#18181B]">Escolha como pagar</h3>
            <button type="button" id="btn-back-step-1" class="text-xs font-semibold text-[#52525B] hover:text-[#18181B] underline underline-offset-4">Alterar entrega</button>
          </div>

          <!-- Amazon-style Option 1: Credit Card -->
          <div class="rounded-2xl border-2 transition-colors overflow-hidden ${checkoutPaymentMethod === 'card' ? 'border-[#242424] bg-white' : 'border-[#E4E4E7] bg-[#FAFAFA]'}">
            <label class="flex items-center justify-between gap-3 p-4 tablet:p-5 cursor-pointer">
              <div class="flex items-center gap-3">
                <input type="radio" name="pay-method" value="card" ${checkoutPaymentMethod === 'card' ? 'checked' : ''} class="accent-[#242424] w-4 h-4" />
                <div class="flex flex-col">
                  <span class="text-sm tablet:text-[15px] font-bold text-[#18181B]">Cartão de crédito</span>
                  <span class="text-xs text-[#71717A]">Em até 6x de ${formatBRL(baseTotal / 6)} sem juros</span>
                </div>
              </div>
              <div class="flex items-center gap-1.5 text-[10px] font-bold tracking-wider text-[#52525B]">
                <span class="px-2 py-0.5 rounded bg-[#F4F4F5] border border-[#E4E4E7]">VISA</span>
                <span class="px-2 py-0.5 rounded bg-[#F4F4F5] border border-[#E4E4E7]">MASTER</span>
                <span class="px-2 py-0.5 rounded bg-[#F4F4F5] border border-[#E4E4E7]">ELO</span>
              </div>
            </label>
            ${
              checkoutPaymentMethod === 'card'
                ? `
              <div class="px-4 tablet:px-5 pb-5 pt-2 border-t border-[#E4E4E7] flex flex-col gap-4">
                <div class="flex flex-col gap-1.5">
                  <label class="text-xs font-medium text-[#18181B]" for="card-number">Número do cartão</label>
                  <input id="card-number" required type="text" inputmode="numeric" maxlength="19" placeholder="0000 0000 0000 0000" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm tabular-nums focus:outline-none focus:border-[#FCC44B]" />
                </div>
                <div class="flex flex-col gap-1.5">
                  <label class="text-xs font-medium text-[#18181B]" for="card-holder">Nome impresso no cartão</label>
                  <input id="card-holder" required type="text" placeholder="COMO ESTÁ NO CARTÃO" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm uppercase focus:outline-none focus:border-[#FCC44B]" />
                </div>
                <div class="grid grid-cols-2 gap-3">
                  <div class="flex flex-col gap-1.5">
                    <label class="text-xs font-medium text-[#18181B]" for="card-exp">Validade</label>
                    <input id="card-exp" required type="text" inputmode="numeric" maxlength="5" placeholder="MM/AA" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm tabular-nums focus:outline-none focus:border-[#FCC44B]" />
                  </div>
                  <div class="flex flex-col gap-1.5">
                    <label class="text-xs font-medium text-[#18181B]" for="card-cvv">Código de segurança (CVV)</label>
                    <input id="card-cvv" required type="password" inputmode="numeric" maxlength="4" placeholder="123" class="h-11 px-3 rounded-lg border border-[#D4D4D8] text-sm tabular-nums focus:outline-none focus:border-[#FCC44B]" />
                  </div>
                </div>
                <div class="flex flex-col gap-1.5">
                  <label class="text-xs font-medium text-[#18181B]" for="card-installments">Parcelamento</label>
                  <select id="card-installments" class="h-11 px-3 rounded-lg border border-[#D4D4D8] bg-white text-sm text-[#18181B] tabular-nums focus:outline-none focus:border-[#FCC44B]">
                    ${[1, 2, 3, 4, 5, 6]
                      .map(
                        (n) =>
                          `<option value="${n}" ${checkoutInstallments === n ? 'selected' : ''}>${n}x de ${formatBRL(baseTotal / n)} sem juros${n === 1 ? ' (à vista)' : ''}</option>`
                      )
                      .join('')}
                  </select>
                </div>
              </div>
            `
                : ''
            }
          </div>

          <!-- Amazon-style Option 2: Pix -->
          <div class="rounded-2xl border-2 transition-colors overflow-hidden ${checkoutPaymentMethod === 'pix' ? 'border-[#242424] bg-white' : 'border-[#E4E4E7] bg-[#FAFAFA]'}">
            <label class="flex items-center justify-between gap-3 p-4 tablet:p-5 cursor-pointer">
              <div class="flex items-center gap-3">
                <input type="radio" name="pay-method" value="pix" ${checkoutPaymentMethod === 'pix' ? 'checked' : ''} class="accent-[#242424] w-4 h-4" />
                <div class="flex flex-col">
                  <span class="text-sm tablet:text-[15px] font-bold text-[#18181B]">Pix</span>
                  <span class="text-xs text-[#71717A]">Aprovação imediata · ${formatBRL(baseTotal * 0.95)}</span>
                </div>
              </div>
              <span class="whitespace-nowrap px-2.5 py-1 rounded-full bg-[#DCFCE7] text-[#14532D] text-[11px] font-bold">5% OFF</span>
            </label>
            ${
              checkoutPaymentMethod === 'pix'
                ? `
              <div class="px-4 tablet:px-5 pb-5 pt-3 border-t border-[#E4E4E7] flex flex-col gap-3 text-xs text-[#52525B] leading-relaxed">
                <p>Ao confirmar o pedido, geramos o <strong>QR Code</strong> e o código <strong>Pix Copia e Cola</strong> válidos por 30 minutos. O pagamento é aprovado em segundos e libera o envio prioritário.</p>
                <div class="p-3 rounded-xl bg-[#DCFCE7]/60 border border-[#BBF7D0] text-[#14532D] font-medium flex items-center justify-between tabular-nums">
                  <span>Você economiza com Pix</span>
                  <strong>${formatBRL(baseTotal * 0.05)}</strong>
                </div>
              </div>
            `
                : ''
            }
          </div>

          <p class="text-xs text-[#71717A]">Ambiente de demonstração gratuito. Nenhuma cobrança real será realizada.</p>
          <button type="submit" id="btn-confirm-order" class="w-full h-12 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] font-semibold text-[15px] inline-flex items-center justify-center gap-2 transition-colors">
            <span>Confirmar pedido · ${formatBRL(finalTotal)}</span>
          </button>
        </form>
      `;

    bodyHtml = `
      <div class="flex flex-wrap items-center gap-2 text-xs font-semibold">
        <span class="whitespace-nowrap px-3 py-1 rounded-full ${checkoutStep >= 1 ? 'bg-[#242424] text-white' : 'bg-[#F4F4F5] text-[#71717A]'}">1. Entrega</span>
        <span class="whitespace-nowrap px-3 py-1 rounded-full ${checkoutStep >= 2 ? 'bg-[#242424] text-white' : 'bg-[#F4F4F5] text-[#71717A]'}">2. Pagamento</span>
        <span class="whitespace-nowrap px-3 py-1 rounded-full bg-[#F4F4F5] text-[#71717A]">3. Confirmado</span>
      </div>
      <div class="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
        <div class="lg:col-span-7">${leftStepHtml}</div>
        ${summaryColumnHtml}
      </div>
    `;
  }

  openModalShell(
    `
    <div role="dialog" aria-modal="true" aria-label="${isCheckout ? 'Checkout DYNO.' : 'Seu Carrinho'}" class="${panelCls}">
      ${!isCheckout && mobile ? '<div class="w-10 h-1 rounded-full bg-[#D4D4D8] mx-auto mb-1"></div>' : ''}
      <div class="${isCheckout ? 'w-full max-w-[1120px] mx-auto flex flex-col gap-6 pt-2' : 'flex flex-col gap-5'}">
        <div class="flex items-center justify-between pb-3 ${isCheckout ? 'border-b border-[#E4E4E7]' : ''}">
          <h2 class="text-xl tablet:text-2xl font-bold text-[#18181B]">${isCheckout ? 'Checkout DYNO.' : `Seu Carrinho (${totalQty})`}</h2>
          <button type="button" data-close-modal aria-label="Fechar" class="w-10 h-10 rounded-lg bg-[#F4F4F5] hover:bg-[#E4E4E7] text-[#18181B] inline-flex items-center justify-center">${renderIcon('X', 20)}</button>
        </div>
        ${bodyHtml}
      </div>
    </div>
  `,
    isCheckout ? 'full' : 'right'
  );

  const slot = $('#modal-slot');
  slot?.querySelectorAll<HTMLButtonElement>('[data-qty-dec]').forEach((b) => {
    b.addEventListener('click', () => {
      const i = Number(b.dataset.qtyDec);
      cart[i].qty -= 1;
      if (cart[i].qty <= 0) cart.splice(i, 1);
      updateCartBadge();
      updatePdpStickyFooter();
      renderCartContent(false);
    });
  });
  slot?.querySelectorAll<HTMLButtonElement>('[data-qty-inc]').forEach((b) => {
    b.addEventListener('click', () => {
      const i = Number(b.dataset.qtyInc);
      cart[i].qty += 1;
      updateCartBadge();
      updatePdpStickyFooter();
      renderCartContent(false);
    });
  });
  $('#btn-go-checkout')?.addEventListener('click', () => {
    checkoutStep = 1;
    renderCartContent(true);
  });

  // Step 1 shipping radio live update (preserves typed form values)
  slot?.querySelectorAll<HTMLInputElement>('input[name="shipping-method"]').forEach((radio) => {
    radio.addEventListener('change', () => {
      checkoutDeliveryData = {
        name: ($<HTMLInputElement>('#chk-name')?.value || '').trim(),
        email: ($<HTMLInputElement>('#chk-email')?.value || '').trim(),
        cep: ($<HTMLInputElement>('#chk-cep')?.value || '').trim(),
        address: ($<HTMLInputElement>('#chk-address')?.value || '').trim(),
        complement: ($<HTMLInputElement>('#chk-complement')?.value || '').trim(),
      };
      checkoutShippingMethod = radio.value === 'express' ? 'express' : 'standard';
      renderCartContent(true);
    });
  });

  $('#checkout-step-1')?.addEventListener('submit', (e) => {
    e.preventDefault();
    checkoutDeliveryData = {
      name: ($<HTMLInputElement>('#chk-name')?.value || '').trim(),
      email: ($<HTMLInputElement>('#chk-email')?.value || '').trim(),
      cep: ($<HTMLInputElement>('#chk-cep')?.value || '').trim(),
      address: ($<HTMLInputElement>('#chk-address')?.value || '').trim(),
      complement: ($<HTMLInputElement>('#chk-complement')?.value || '').trim(),
    };
    checkoutStep = 2;
    renderCartContent(true);
  });

  // Step 2 Amazon-style payment switcher + card formatting
  $('#btn-back-step-1')?.addEventListener('click', () => {
    checkoutStep = 1;
    renderCartContent(true);
  });
  slot?.querySelectorAll<HTMLInputElement>('input[name="pay-method"]').forEach((radio) => {
    radio.addEventListener('change', () => {
      checkoutPaymentMethod = radio.value === 'pix' ? 'pix' : 'card';
      renderCartContent(true);
    });
  });
  $('#card-installments')?.addEventListener('change', (e) => {
    checkoutInstallments = Number((e.currentTarget as HTMLSelectElement).value) || 1;
    renderCartContent(true);
  });
  const cardNumInput = $<HTMLInputElement>('#card-number');
  cardNumInput?.addEventListener('input', () => {
    const digits = cardNumInput.value.replace(/\D/g, '').slice(0, 16);
    cardNumInput.value = digits.replace(/(\d{4})(?=\d)/g, '$1 ');
  });
  const cardExpInput = $<HTMLInputElement>('#card-exp');
  cardExpInput?.addEventListener('input', () => {
    const digits = cardExpInput.value.replace(/\D/g, '').slice(0, 4);
    cardExpInput.value = digits.length > 2 ? `${digits.slice(0, 2)}/${digits.slice(2)}` : digits;
  });

  $('#checkout-step-2')?.addEventListener('submit', (e) => {
    e.preventDefault();
    lastOrderNumber = `DYNO-${Math.floor(1000 + Math.random() * 9000)}`;
    checkoutStep = 3;
    cart = [];
    pdpAddedToCart = false;
    updateCartBadge();
    updatePdpStickyFooter();
    renderCartContent(true);
  });

  $('#btn-confirm-home')?.addEventListener('click', goToHomeTop);
}

function openSizeGuideModal() {
  const mobile = isMobileOrTablet();
  const panelCls = mobile
    ? 'pointer-events-auto sheet-panel w-full max-h-[90svh] overflow-y-auto bg-white rounded-t-[24px] p-5 pt-3 flex flex-col gap-5 text-left shadow-2xl'
    : 'pointer-events-auto sheet-panel w-full max-w-[520px] bg-white rounded-2xl p-6 flex flex-col gap-5 text-left shadow-2xl border border-[#E4E4E7]';

  openModalShell(
    `
    <div role="dialog" aria-label="Guia de numeração inteligente" class="${panelCls}">
      ${mobile ? '<div class="w-10 h-1 rounded-full bg-[#D4D4D8] mx-auto"></div>' : ''}
      <div class="flex items-center justify-between">
        <h2 class="text-xl font-bold text-[#18181B]">Conversão BR / EU / US</h2>
        <button type="button" data-close-modal aria-label="Fechar guia" class="w-10 h-10 rounded-lg hover:bg-[#F4F4F5] inline-flex items-center justify-center">${renderIcon('X', 20)}</button>
      </div>
      <div class="p-4 rounded-xl bg-[#FAFAFA] border border-[#E4E4E7] flex flex-col gap-3">
        <label class="text-xs font-semibold text-[#18181B]">Seu tênis casual (BR): <strong id="calc-casual-val" class="tabular-nums">40</strong></label>
        <input id="calc-casual-range" type="range" min="35" max="44" value="40" class="w-full accent-[#242424]" />
        <div class="grid grid-cols-2 gap-2 pt-1">
          <button type="button" id="fit-comfort" class="h-10 rounded-lg bg-[#242424] text-white text-xs font-semibold">Conforto / Longas sessões</button>
          <button type="button" id="fit-perf" class="h-10 rounded-lg bg-white border border-[#D4D4D8] text-[#18181B] text-xs font-semibold">Performance / Boulder</button>
        </div>
        <div class="p-3 rounded-lg bg-[#FEF3C7] text-[#422006] text-sm font-medium tabular-nums" id="calc-result">
          Recomendação DYNO.: <strong>40 BR</strong> (EU 42 · US 9.0)
        </div>
      </div>
      <table class="w-full text-xs text-left border-collapse tabular-nums">
        <thead><tr class="border-b border-[#E4E4E7] text-[#71717A]"><th class="py-2">BR</th><th class="py-2">EU</th><th class="py-2">US</th><th class="py-2">Pé (cm)</th></tr></thead>
        <tbody class="divide-y divide-[#F4F4F5] text-[#18181B] font-medium">
          <tr><td class="py-2">37</td><td>39</td><td>6.5</td><td>24.5 cm</td></tr>
          <tr><td class="py-2">38</td><td>40</td><td>7.5</td><td>25.0 cm</td></tr>
          <tr><td class="py-2">39</td><td>41</td><td>8.0</td><td>25.8 cm</td></tr>
          <tr><td class="py-2">40</td><td>42</td><td>9.0</td><td>26.5 cm</td></tr>
          <tr><td class="py-2">41</td><td>43</td><td>10.0</td><td>27.2 cm</td></tr>
          <tr><td class="py-2">42</td><td>44</td><td>10.5</td><td>28.0 cm</td></tr>
        </tbody>
      </table>
    </div>
  `,
    'center'
  );

  let mode: 'comfort' | 'perf' = 'comfort';
  const range = $<HTMLInputElement>('#calc-casual-range');
  const valEl = $('#calc-casual-val');
  const resEl = $('#calc-result');
  const bConf = $('#fit-comfort');
  const bPerf = $('#fit-perf');

  const updateCalc = () => {
    const casual = Number(range?.value || 40);
    if (valEl) valEl.textContent = String(casual);
    const recBR = mode === 'perf' ? Math.max(35, casual - 1) : casual;
    if (resEl) resEl.innerHTML = `Recomendação DYNO. (${mode === 'perf' ? 'Performance' : 'Conforto'}): <strong>${recBR} BR</strong> (EU ${recBR + 2} · US ${(recBR - 31).toFixed(1)})`;
  };

  range?.addEventListener('input', updateCalc);
  bConf?.addEventListener('click', () => {
    mode = 'comfort';
    bConf.className = 'h-10 rounded-lg bg-[#242424] text-white text-xs font-semibold';
    if (bPerf) bPerf.className = 'h-10 rounded-lg bg-white border border-[#D4D4D8] text-[#18181B] text-xs font-semibold';
    updateCalc();
  });
  bPerf?.addEventListener('click', () => {
    mode = 'perf';
    bPerf.className = 'h-10 rounded-lg bg-[#242424] text-white text-xs font-semibold';
    if (bConf) bConf.className = 'h-10 rounded-lg bg-white border border-[#D4D4D8] text-[#18181B] text-xs font-semibold';
    updateCalc();
  });
}

function openMobileMenuSheet() {
  openModalShell(
    `
    <div role="dialog" aria-label="Menu de navegação" class="pointer-events-auto sheet-panel w-full bg-white rounded-t-[24px] p-6 pt-3 flex flex-col gap-5 text-left shadow-2xl">
      <div class="w-10 h-1 rounded-full bg-[#D4D4D8] mx-auto"></div>
      <div class="flex items-center justify-between">
        <span class="dyno-wordmark text-2xl text-[#18181B]">DYNO<span class="text-[#FCC44B]">.</span></span>
        <button type="button" data-close-modal aria-label="Fechar menu" class="w-10 h-10 rounded-lg hover:bg-[#F4F4F5] inline-flex items-center justify-center">${renderIcon('X', 20)}</button>
      </div>
      <nav class="flex flex-col gap-1 text-base font-semibold text-[#18181B]">
        <a href="#colecoes" data-close-modal class="h-12 px-3 rounded-lg hover:bg-[#F4F4F5] flex items-center justify-between">Novas coleções ${renderIcon('ChevronRight', 18)}</a>
        <a href="#mais-vendidos" data-close-modal class="h-12 px-3 rounded-lg hover:bg-[#F4F4F5] flex items-center justify-between">Mais vendidos ${renderIcon('ChevronRight', 18)}</a>
        <a href="#sobre" data-close-modal class="h-12 px-3 rounded-lg hover:bg-[#F4F4F5] flex items-center justify-between">Propósito ${renderIcon('ChevronRight', 18)}</a>
      </nav>
    </div>
  `,
    'bottom'
  );
}

// ============================================================================
// 8. 21ST.DEV SPOTLIGHT BENTO + BLUR SCROLL REVEAL + BOOTSTRAP
// ============================================================================
function initSpotlightAndReveal() {
  document.querySelectorAll<HTMLElement>('.spotlight-card').forEach((card) => {
    card.addEventListener('pointermove', (e) => {
      const r = card.getBoundingClientRect();
      card.style.setProperty('--spot-x', `${e.clientX - r.left}px`);
      card.style.setProperty('--spot-y', `${e.clientY - r.top}px`);
    });
  });

  const io = new IntersectionObserver(
    (entries) => {
      entries.forEach((e) => {
        if (e.isIntersecting) {
          e.target.classList.add('is-visible');
          io.unobserve(e.target);
        }
      });
    },
    { threshold: 0.1 }
  );
  document.querySelectorAll('.reveal').forEach((el) => io.observe(el));
}

document.addEventListener('DOMContentLoaded', () => {
  initPreloader();
  initScrollChoreography();
  initCarouselControls();
  initFilters();
  initSpotlightAndReveal();
  const sobreSection = $('#sobre');
  if (sobreSection) mountPurposeGallery(sobreSection);

  // Deep-link support (?produto=...)
  const initialPid = new URLSearchParams(window.location.search).get('produto');
  if (initialPid) {
    const prod = PRODUCTS.find((p) => p.id === initialPid);
    if (prod) openProductView(prod, false);
  }

  $('#nav-logo')?.addEventListener('click', (e) => {
    e.preventDefault();
    goToHomeTop();
  });
  $('#btn-open-cart')?.addEventListener('click', () => openCartOverlay(false));
  $('#btn-open-mobile-menu')?.addEventListener('click', openMobileMenuSheet);
  $('#modal-backdrop')?.addEventListener('click', closeModal);
  window.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') closeModal();
  });
});
