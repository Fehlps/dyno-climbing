import { renderIcon } from './icons';

export interface PhantomGalleryItem {
  id: string;
  productId: string;
  title: string;
  subtitle: string;
  year: number;
  desc: string;
  src: string;
}

export interface PhantomGalleryOptions {
  container: HTMLElement;
  items: PhantomGalleryItem[];
  onOpenProduct: (productId: string) => void;
  onActiveChange?: (item: PhantomGalleryItem) => void;
}

export interface PhantomGalleryHandle {
  step: (dir: -1 | 1) => void;
  dispose: () => void;
}

const CFG = {
  cellWidthDesktop: 320,
  cellHeightDesktop: 240,
  cellWidthMobile: 240,
  cellHeightMobile: 185,
  cellPadding: 10,
  gap: 10,
  arcAmount: 0.55,
  arcMaxAngleDeg: 24,
  edgeFade: 0.22,
  parallaxStrength: 0.08,
  parallaxEase: 0.12,
  throwFriction: 0.92,
  throwVelocityScale: 0.95,
  throwMinSpeed: 70,
  throwMaxSpeed: 2200,
  zoomValue: 0.84,
  DRAG_THRESHOLD: 5,
  PRESS_ZOOM_DELAY: 140,
};

const clamp = (v: number, min: number, max: number) => Math.max(min, Math.min(max, v));
const toRad = (d: number) => (d * Math.PI) / 180;

function calcArcTransform(
  cellCenterX: number,
  viewportW: number,
  arcMaxAngleDeg: number,
  arcAmount: number
) {
  const maxAngle = toRad(arcMaxAngleDeg) * clamp(arcAmount, 0, 1);
  if (maxAngle === 0) return { z: 0, yawDeg: 0, edgeFactor: 0 };
  const dx = (cellCenterX - viewportW / 2) / Math.max(1, viewportW / 2);
  const angle = clamp(dx, -1.5, 1.5) * maxAngle;
  const radius = viewportW / (2 * Math.sin(Math.max(0.001, maxAngle)));
  const z = -radius * (Math.cos(angle) - 1);
  const yawDeg = -(angle * 180) / Math.PI;
  return { z, yawDeg, edgeFactor: Math.min(1, Math.abs(dx)) };
}

export function mountPhantomGallery(opts: PhantomGalleryOptions): PhantomGalleryHandle {
  const { container, items, onOpenProduct, onActiveChange } = opts;

  container.innerHTML = `
    <div class="pg-root relative w-full h-full overflow-hidden bg-[#0D0D0F] select-none">
      <div class="pg-stage absolute inset-0" style="perspective: 1100px; transform-style: preserve-3d; touch-action: pan-y; cursor: grab;">
        <div class="pg-grid absolute inset-0" style="transform-style: preserve-3d;"></div>
      </div>

      <!-- Subtle Dark Cinema Dim + Cursor Spotlight + Light Editorial Chromatic Edge Swirl -->
      <div class="pg-dim pointer-events-none absolute inset-0 z-10 bg-black/30"></div>
      <div class="pg-spotlight pointer-events-none absolute inset-0 z-10"></div>
      <div class="pg-chroma-ring pointer-events-none absolute inset-0 z-10"></div>
      <div class="pg-vignette pointer-events-none absolute inset-0 z-10"></div>

      <!-- Click-to-Focus Overlay (Contained cleanly within viewport when open) -->
      <div class="pg-focus-dim fixed inset-0 z-50 bg-black/80 backdrop-blur-sm opacity-0 pointer-events-none transition-opacity duration-500"></div>
      <div
        class="pg-focus-card fixed z-50 rounded-2xl overflow-hidden bg-[#141416] border border-white/15 opacity-0 pointer-events-none shadow-2xl"
        style="transform-style: preserve-3d;"
        role="dialog"
        aria-label="Detalhe da coleção"
      >
        <div class="relative w-full h-full">
          <img class="pg-focus-img w-full h-full object-cover block" alt="" />
          <div class="pointer-events-none absolute inset-0 bg-gradient-to-t from-[#0D0D0F] via-[#0D0D0F]/35 to-transparent"></div>
          <button
            type="button"
            class="pg-focus-close absolute top-4 right-4 z-20 w-10 h-10 rounded-full bg-black/65 hover:bg-black/90 border border-white/15 text-white inline-flex items-center justify-center transition-colors"
            aria-label="Fechar visualização"
          >
            ${renderIcon('X', 18)}
          </button>
          <div class="pg-cap absolute left-5 right-5 bottom-5 flex flex-col gap-2 text-left">
            <div class="flex items-baseline justify-between gap-3 font-mono text-xs uppercase tracking-wider text-[#FCC44B]">
              <span class="pg-focus-title font-bold text-sm tablet:text-base text-white"></span>
              <span class="pg-focus-year"></span>
            </div>
            <p class="pg-focus-sub text-xs font-medium text-[#D4D4D8]"></p>
            <div class="font-mono text-xs leading-relaxed text-white/85 min-h-[36px]">
              <span class="pg-focus-desc"></span><span class="pg-caret inline-block w-1.5 h-3.5 bg-[#FCC44B] align-middle ml-1" hidden></span>
            </div>
            <div class="pt-2">
              <button
                type="button"
                class="pg-focus-cta inline-flex items-center gap-2 h-10 px-5 rounded-lg bg-[#FCC44B] hover:bg-[#FFD270] text-[#18181B] font-semibold text-sm transition-colors"
              >
                <span>Ver produto</span>
                ${renderIcon('ArrowRight', 15)}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  `;

  const root = container.querySelector<HTMLDivElement>('.pg-root')!;
  const stage = container.querySelector<HTMLDivElement>('.pg-stage')!;
  const grid = container.querySelector<HTMLDivElement>('.pg-grid')!;
  const spotlightEl = container.querySelector<HTMLDivElement>('.pg-spotlight')!;
  const chromaRing = container.querySelector<HTMLDivElement>('.pg-chroma-ring')!;
  const focusDim = container.querySelector<HTMLDivElement>('.pg-focus-dim')!;
  const focusCard = container.querySelector<HTMLDivElement>('.pg-focus-card')!;
  const focusImg = container.querySelector<HTMLImageElement>('.pg-focus-img')!;
  const focusTitle = container.querySelector<HTMLSpanElement>('.pg-focus-title')!;
  const focusYear = container.querySelector<HTMLSpanElement>('.pg-focus-year')!;
  const focusSub = container.querySelector<HTMLParagraphElement>('.pg-focus-sub')!;
  const focusDesc = container.querySelector<HTMLSpanElement>('.pg-focus-desc')!;
  const focusCaret = container.querySelector<HTMLSpanElement>('.pg-caret')!;
  const focusClose = container.querySelector<HTMLButtonElement>('.pg-focus-close')!;
  const focusCta = container.querySelector<HTMLButtonElement>('.pg-focus-cta')!;

  const getBaseCell = () =>
    window.innerWidth < 768
      ? { w: CFG.cellWidthMobile, h: CFG.cellHeightMobile }
      : { w: CFG.cellWidthDesktop, h: CFG.cellHeightDesktop };

  let baseCell = getBaseCell();
  let currentScale = 1;
  let targetScale = 1;
  let offset = { x: 0, y: 0 };
  let targetOffset = { x: 0, y: 0 };
  let inertia = { x: 0, y: 0 };
  let velocity = { x: 0, y: 0 };
  let mouseOffset = { x: 0, y: 0 };
  let targetMouseOff = { x: 0, y: 0 };

  let isPressing = false;
  let isDragging = false;
  let inertiaActive = false;
  let pressPos = { x: 0, y: 0 };
  let startOffset = { x: 0, y: 0 };
  let lastMove = { x: 0, y: 0, t: performance.now() };
  let pressTimer: number | null = null;
  let lastTime = performance.now();
  let rafId = 0;

  let focusOn = false;
  let focusCell: HTMLDivElement | null = null;
  let focusProductId = items[0]?.productId || 'dyno-apex-pro';
  let typeTimer: number | null = null;
  let lastNotifiedId = '';

  const cellCache: Record<string, HTMLDivElement> = {};

  function ensureCell(gx: number, gy: number) {
    const key = `${gx}_${gy}`;
    let el = cellCache[key];
    if (!el) {
      el = document.createElement('div');
      el.className = 'pg-cell';
      el.innerHTML = `
        <div class="pg-thumb-wrap">
          <div class="pg-thumb"></div>
          <div class="pg-thumb-chroma-r"></div>
          <div class="pg-thumb-chroma-b"></div>
        </div>
        <div class="pg-meta">
          <span class="pg-title"></span>
          <span class="pg-year"></span>
        </div>
      `;
      grid.appendChild(el);
      cellCache[key] = el;
    }
    return el;
  }

  function render() {
    const rect = stage.getBoundingClientRect();
    const vw = Math.max(320, rect.width);
    const vh = Math.max(360, rect.height);
    const cw = baseCell.w * currentScale;
    const ch = baseCell.h * currentScale;

    const visX = offset.x + mouseOffset.x + inertia.x;
    const visY = offset.y + mouseOffset.y + inertia.y;

    const cols = Math.ceil(vw / cw) + 4;
    const rows = Math.ceil(vh / ch) + 4;
    const startX = Math.floor(-visX / cw) - 2;
    const startY = Math.floor(-visY / ch) - 2;
    const active = new Set<string>();

    // Subtle motion-reactive chromatic aberration intensity (light & refined!)
    const speed = Math.hypot(velocity.x, velocity.y);
    const motionChroma = isDragging ? 0.85 : clamp(speed / 950, 0, 0.9);
    root.style.setProperty('--pg-chroma', (0.28 + motionChroma * 0.72).toFixed(3));
    chromaRing.style.opacity = String(0.32 + motionChroma * 0.45);

    let closestDist = Infinity;
    let centerItem: PhantomGalleryItem | null = null;

    for (let y = startY; y < startY + rows; y++) {
      for (let x = startX; x < startX + cols; x++) {
        const idx = ((x + y * 2) % items.length + items.length) % items.length;
        const item = items[idx];
        const key = `${x}_${y}`;
        active.add(key);

        const el = ensureCell(x, y);
        const tileLeft = x * cw + visX;
        const tileTop = y * ch + visY;
        const cx = tileLeft + cw / 2;
        const cy = tileTop + ch / 2;

        const distToCenter = Math.hypot(cx - vw / 2, cy - vh / 2);
        if (distToCenter < closestDist) {
          closestDist = distToCenter;
          centerItem = item;
        }

        const { z, yawDeg, edgeFactor } = calcArcTransform(
          cx,
          vw,
          CFG.arcMaxAngleDeg,
          CFG.arcAmount
        );
        const sc = 1 - CFG.edgeFade * (edgeFactor * edgeFactor);
        const op = 1 - 0.35 * (edgeFactor * CFG.arcAmount);

        el.style.left = `${tileLeft}px`;
        el.style.top = `${tileTop}px`;
        el.style.width = `${cw}px`;
        el.style.height = `${ch}px`;
        el.style.padding = `${CFG.cellPadding}px`;
        el.style.transform = `translate3d(0, 0, ${z.toFixed(1)}px) rotateY(${yawDeg.toFixed(2)}deg) scale(${sc.toFixed(3)})`;
        el.style.opacity = op.toFixed(3);

        // Edge cells get subtle editorial RGB fringe (inspired by reference, kept tasteful!)
        const edgeShift = (edgeFactor * 2.2 + motionChroma * 2.6).toFixed(2);
        el.style.setProperty('--rgb-shift', `${edgeShift}px`);

        if (el.dataset.itemId !== item.id) {
          el.dataset.itemId = item.id;
          el.dataset.productId = item.productId;
          el.dataset.src = item.src;
          el.dataset.title = item.title;
          el.dataset.subtitle = item.subtitle;
          el.dataset.year = String(item.year);
          el.dataset.desc = item.desc;

          const thumb = el.querySelector<HTMLDivElement>('.pg-thumb')!;
          const cr = el.querySelector<HTMLDivElement>('.pg-thumb-chroma-r')!;
          const cb = el.querySelector<HTMLDivElement>('.pg-thumb-chroma-b')!;
          thumb.style.backgroundImage = `url(${item.src})`;
          cr.style.backgroundImage = `url(${item.src})`;
          cb.style.backgroundImage = `url(${item.src})`;
          el.querySelector<HTMLSpanElement>('.pg-title')!.textContent = item.title;
          el.querySelector<HTMLSpanElement>('.pg-year')!.textContent = String(item.year);
        }
      }
    }

    for (const key in cellCache) {
      if (!active.has(key)) {
        cellCache[key].remove();
        delete cellCache[key];
      }
    }

    if (centerItem && centerItem.id !== lastNotifiedId) {
      lastNotifiedId = centerItem.id;
      onActiveChange?.(centerItem);
    }
  }

  function tick() {
    const now = performance.now();
    const dt = Math.min(0.05, (now - lastTime) / 1000);
    lastTime = now;

    currentScale += (targetScale - currentScale) * 0.14;
    if (Math.abs(currentScale - targetScale) < 0.002) currentScale = targetScale;

    if (!isDragging) {
      offset.x += (targetOffset.x - offset.x) * 0.13;
      offset.y += (targetOffset.y - offset.y) * 0.13;
    }

    if (inertiaActive) {
      const f = Math.pow(CFG.throwFriction, dt * 60);
      velocity.x *= f;
      velocity.y *= f;
      const speed = Math.hypot(velocity.x, velocity.y);
      if (speed < 4) {
        inertiaActive = false;
        offset.x += inertia.x;
        offset.y += inertia.y;
        targetOffset = { ...offset };
        inertia = { x: 0, y: 0 };
        velocity = { x: 0, y: 0 };
      } else {
        inertia.x += velocity.x * dt;
        inertia.y += velocity.y * dt;
      }
    }

    const applyPa = !isDragging && !isPressing && !focusOn;
    const paTx = applyPa ? targetMouseOff.x : 0;
    const paTy = applyPa ? targetMouseOff.y : 0;
    mouseOffset.x += (paTx - mouseOffset.x) * CFG.parallaxEase;
    mouseOffset.y += (paTy - mouseOffset.y) * CFG.parallaxEase;

    render();
    rafId = requestAnimationFrame(tick);
  }
  rafId = requestAnimationFrame(tick);

  function commitInertia() {
    offset = { x: offset.x + inertia.x, y: offset.y + inertia.y };
    targetOffset = { ...offset };
    inertia = { x: 0, y: 0 };
    inertiaActive = false;
  }

  function updateSpotlight(clientX: number, clientY: number) {
    const rect = stage.getBoundingClientRect();
    spotlightEl.style.setProperty('--mx', `${clientX - rect.left}px`);
    spotlightEl.style.setProperty('--my', `${clientY - rect.top}px`);
  }

  // Initial spotlight centered
  spotlightEl.style.setProperty('--mx', '50%');
  spotlightEl.style.setProperty('--my', '50%');

  const onPointerDown = (e: PointerEvent) => {
    if (focusOn) return;
    if (inertiaActive || inertia.x !== 0 || inertia.y !== 0) commitInertia();
    stage.setPointerCapture(e.pointerId);
    isPressing = true;
    isDragging = false;
    lastMove = { x: e.clientX, y: e.clientY, t: performance.now() };
    velocity = { x: 0, y: 0 };
    pressPos = { x: e.clientX, y: e.clientY };
    startOffset = { ...offset };

    if (pressTimer) clearTimeout(pressTimer);
    pressTimer = window.setTimeout(() => {
      if (!isDragging && isPressing) targetScale = CFG.zoomValue;
    }, CFG.PRESS_ZOOM_DELAY);
  };

  const onPointerMove = (e: PointerEvent) => {
    updateSpotlight(e.clientX, e.clientY);
    if (isPressing) {
      const now = performance.now();
      const dt = Math.max(0.001, (now - lastMove.t) / 1000);
      const dx = e.clientX - lastMove.x;
      const dy = e.clientY - lastMove.y;
      const vx = clamp((dx / dt) * CFG.throwVelocityScale, -CFG.throwMaxSpeed, CFG.throwMaxSpeed);
      const vy = clamp((dy / dt) * CFG.throwVelocityScale, -CFG.throwMaxSpeed, CFG.throwMaxSpeed);
      velocity.x = vx * 0.6 + velocity.x * 0.4;
      velocity.y = vy * 0.6 + velocity.y * 0.4;
      lastMove = { x: e.clientX, y: e.clientY, t: now };
    } else if (!focusOn) {
      const rect = stage.getBoundingClientRect();
      const mx = e.clientX - rect.left;
      const my = e.clientY - rect.top;
      targetMouseOff.x = (rect.width / 2 - mx) * CFG.parallaxStrength;
      targetMouseOff.y = (rect.height / 2 - my) * CFG.parallaxStrength;
    }

    if (!isPressing) return;
    const dx = e.clientX - pressPos.x;
    const dy = e.clientY - pressPos.y;
    if (!isDragging && Math.hypot(dx, dy) > CFG.DRAG_THRESHOLD) {
      isDragging = true;
      stage.style.cursor = 'grabbing';
      startOffset = { ...offset };
    }
    if (isDragging) {
      offset.x = startOffset.x + dx;
      offset.y = startOffset.y + dy;
      targetOffset = { ...offset };
    }
  };

  const endPress = (e?: PointerEvent) => {
    const wasDragging = isDragging;
    isPressing = false;
    if (pressTimer) {
      clearTimeout(pressTimer);
      pressTimer = null;
    }
    const speed = Math.hypot(velocity.x, velocity.y);
    if (wasDragging && speed >= CFG.throwMinSpeed) {
      inertiaActive = true;
    } else {
      inertiaActive = false;
      inertia = { x: 0, y: 0 };
      velocity = { x: 0, y: 0 };
    }
    isDragging = false;
    stage.style.cursor = 'grab';
    targetScale = 1;

    if (!wasDragging && e && e.type === 'pointerup') {
      const hit = document.elementFromPoint(e.clientX, e.clientY) as HTMLElement | null;
      const cell = hit?.closest<HTMLDivElement>('.pg-cell');
      if (cell) openFocus(cell);
    }
  };

  // Focus Mode + Monospaced Typewriter + 3D Tilt
  const stopTypewriter = () => {
    if (typeTimer) {
      clearTimeout(typeTimer);
      typeTimer = null;
    }
    focusCaret.hidden = true;
  };

  const runTypewriter = (snap: { title: string; year: string; desc: string }) => {
    stopTypewriter();
    focusTitle.textContent = '';
    focusYear.textContent = '';
    focusDesc.textContent = '';
    focusCaret.hidden = false;

    const parts = [
      { el: focusTitle, text: snap.title, speed: 36 },
      { el: focusYear, text: snap.year, speed: 35 },
      { el: focusDesc, text: snap.desc, speed: 16 },
    ];
    let pi = 0;
    let ci = 0;
    const step = () => {
      if (pi >= parts.length) {
        typeTimer = window.setTimeout(() => {
          focusCaret.hidden = true;
        }, 400);
        return;
      }
      const p = parts[pi];
      if (ci < p.text.length) {
        p.el.textContent += p.text[ci++];
        typeTimer = window.setTimeout(step, p.speed + Math.random() * 14);
      } else {
        pi++;
        ci = 0;
        typeTimer = window.setTimeout(step, 120);
      }
    };
    step();
  };

  let tiltRX = 0;
  let tiltRY = 0;
  let tiltTX = 0;
  let tiltTY = 0;
  function tiltTick() {
    if (!focusOn) return;
    tiltRX += (tiltTX - tiltRX) * 0.14;
    tiltRY += (tiltTY - tiltRY) * 0.14;
    focusCard.style.transform = `translate(-50%, -50%) perspective(1200px) rotateX(${tiltRX.toFixed(2)}deg) rotateY(${tiltRY.toFixed(2)}deg) scale(1)`;
    requestAnimationFrame(tiltTick);
  }

  function openFocus(cell: HTMLDivElement) {
    const rect = cell.getBoundingClientRect();
    const cx = rect.left + rect.width / 2;
    const cy = rect.top + rect.height / 2;
    const finalW = Math.min(540, window.innerWidth * 0.88);
    const finalH = Math.min(460, finalW * 0.86);
    const initScale = rect.width / finalW;

    const snap = {
      src: cell.dataset.src || '',
      title: cell.dataset.title || '',
      subtitle: cell.dataset.subtitle || '',
      year: cell.dataset.year || '2026',
      desc: cell.dataset.desc || '',
      productId: cell.dataset.productId || 'dyno-apex-pro',
    };

    focusProductId = snap.productId;
    focusImg.src = snap.src;
    focusImg.alt = snap.title;
    focusSub.textContent = snap.subtitle;
    focusTitle.textContent = '';
    focusYear.textContent = '';
    focusDesc.textContent = '';

    focusCard.style.width = `${finalW}px`;
    focusCard.style.height = `${finalH}px`;
    focusCard.style.transition = 'none';
    focusCard.style.left = `${cx}px`;
    focusCard.style.top = `${cy}px`;
    focusCard.style.transform = `translate(-50%, -50%) scale(${initScale})`;
    focusCard.style.opacity = '0';
    void focusCard.offsetHeight;

    focusCard.style.transition =
      'left 0.55s cubic-bezier(0.22, 1, 0.36, 1), top 0.55s cubic-bezier(0.22, 1, 0.36, 1), transform 0.6s cubic-bezier(0.34, 1.2, 0.64, 1), opacity 0.3s ease';
    focusCard.style.opacity = '1';
    focusCard.style.left = `${window.innerWidth / 2}px`;
    focusCard.style.top = `${window.innerHeight / 2}px`;
    focusCard.style.transform = 'translate(-50%, -50%) scale(1)';

    focusDim.style.opacity = '1';
    focusDim.style.pointerEvents = 'auto';
    focusCard.style.pointerEvents = 'auto';
    focusOn = true;
    focusCell = cell;
    tiltRX = tiltRY = tiltTX = tiltTY = 0;

    window.setTimeout(() => {
      if (!focusOn) return;
      runTypewriter(snap);
      requestAnimationFrame(tiltTick);
    }, 450);
  }

  function closeFocus() {
    if (!focusOn) return;
    stopTypewriter();
    const finalW = parseFloat(focusCard.style.width) || 480;
    let toLeft = window.innerWidth / 2;
    let toTop = window.innerHeight / 2;
    let toScale = 0.4;

    if (focusCell && document.body.contains(focusCell)) {
      const rect = focusCell.getBoundingClientRect();
      toLeft = rect.left + rect.width / 2;
      toTop = rect.top + rect.height / 2;
      toScale = rect.width / finalW;
    }

    focusCard.style.left = `${toLeft}px`;
    focusCard.style.top = `${toTop}px`;
    focusCard.style.transform = `translate(-50%, -50%) scale(${toScale})`;
    focusCard.style.opacity = '0';
    focusDim.style.opacity = '0';
    focusDim.style.pointerEvents = 'none';
    focusCard.style.pointerEvents = 'none';
    focusOn = false;
    focusCell = null;
  }

  const onTiltMove = (e: MouseEvent) => {
    if (!focusOn) return;
    const rect = focusCard.getBoundingClientRect();
    const dx = (e.clientX - (rect.left + rect.width / 2)) / (rect.width / 2);
    const dy = (e.clientY - (rect.top + rect.height / 2)) / (rect.height / 2);
    tiltTY = clamp(dx, -1.2, 1.2) * 8;
    tiltTX = -clamp(dy, -1.2, 1.2) * 8;
  };

  const onKeyDown = (e: KeyboardEvent) => {
    if (e.key === 'Escape' && focusOn) closeFocus();
  };

  const onResize = () => {
    baseCell = getBaseCell();
  };

  stage.addEventListener('pointerdown', onPointerDown);
  stage.addEventListener('pointermove', onPointerMove);
  stage.addEventListener('pointerup', endPress);
  stage.addEventListener('pointercancel', endPress);
  stage.addEventListener('pointerleave', () => {
    targetMouseOff = { x: 0, y: 0 };
  });
  focusDim.addEventListener('click', closeFocus);
  focusClose.addEventListener('click', (e) => {
    e.stopPropagation();
    closeFocus();
  });
  focusCta.addEventListener('click', (e) => {
    e.stopPropagation();
    const pid = focusProductId;
    closeFocus();
    onOpenProduct(pid);
  });
  window.addEventListener('mousemove', onTiltMove);
  window.addEventListener('keydown', onKeyDown);
  window.addEventListener('resize', onResize);

  return {
    step: (dir: -1 | 1) => {
      if (inertiaActive) commitInertia();
      targetOffset.x -= dir * baseCell.w;
    },
    dispose: () => {
      cancelAnimationFrame(rafId);
      stopTypewriter();
      stage.removeEventListener('pointerdown', onPointerDown);
      stage.removeEventListener('pointermove', onPointerMove);
      stage.removeEventListener('pointerup', endPress);
      stage.removeEventListener('pointercancel', endPress);
      window.removeEventListener('mousemove', onTiltMove);
      window.removeEventListener('keydown', onKeyDown);
      window.removeEventListener('resize', onResize);
    },
  };
}
