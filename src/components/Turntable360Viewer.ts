export interface Turntable360Handle {
  resetView: () => void;
  toggleAutoRotate: () => boolean;
  dispose: () => void;
}

export interface Turntable360Options {
  container: HTMLElement;
  frames: string[];
  alt: string;
}

export function mountTurntable360(opts: Turntable360Options): Turntable360Handle {
  const { container, frames, alt } = opts;
  const total = Math.max(1, frames.length);
  const stepDeg = 360 / total;

  container.innerHTML = `
    <div class="relative w-full h-full flex items-center justify-center overflow-hidden bg-[#0B0B0D] select-none" style="touch-action: none; cursor: grab; perspective: 1200px;">
      <img
        id="tt-frame-img"
        src="${frames[0]}"
        alt="${alt}"
        draggable="false"
        class="w-[min(86vw,560px)] h-[min(78vh,560px)] object-contain pointer-events-none will-change-transform"
        style="mask-image: radial-gradient(circle at 50% 50%, black 62%, transparent 96%); -webkit-mask-image: radial-gradient(circle at 50% 50%, black 62%, transparent 96%);"
      />
      <!-- Real-time 360° degree badge & zoom indicator -->
      <div class="pointer-events-none absolute top-4 left-4 flex items-center gap-2">
        <span id="tt-deg-badge" class="px-3 py-1 rounded-full bg-[#18181B]/85 backdrop-blur border border-white/10 text-xs font-mono font-semibold text-[#FCC44B] tabular-nums">
          0° · 360° HD
        </span>
        <span id="tt-zoom-badge" class="hidden px-2.5 py-1 rounded-full bg-[#18181B]/85 backdrop-blur border border-white/10 text-xs font-mono text-white/80 tabular-nums">
          1.0×
        </span>
      </div>
      <!-- Bottom 360° smooth progress bar -->
      <div class="pointer-events-none absolute bottom-5 left-1/2 -translate-x-1/2 w-56 h-1 rounded-full bg-white/15 overflow-hidden">
        <div id="tt-progress-fill" class="h-full bg-[#FCC44B]" style="width: 0%"></div>
      </div>
    </div>
  `;

  // Preload all crisp 1024px WebP frames into memory for 60fps zero-flicker rotation
  frames.forEach((src) => {
    const im = new Image();
    im.src = src;
  });

  const stage = container.firstElementChild as HTMLDivElement;
  const imgEl = container.querySelector<HTMLImageElement>('#tt-frame-img')!;
  const degBadge = container.querySelector<HTMLSpanElement>('#tt-deg-badge')!;
  const zoomBadge = container.querySelector<HTMLSpanElement>('#tt-zoom-badge')!;
  const progressFill = container.querySelector<HTMLDivElement>('#tt-progress-fill')!;

  let degFloat = 0; // continuous [0..360)
  let velocity = 0;
  let zoom = 1;
  let targetZoom = 1;
  let isDragging = false;
  let prevX = 0;
  let autoRotate = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let lastFrameIdx = 0;
  let lastShownDeg = -1;
  let rafId = 0;
  let lastT = performance.now();

  function renderFrame() {
    const normDeg = ((degFloat % 360) + 360) % 360;
    const degInt = Math.floor(normDeg);
    const exactFrame = normDeg / stepDeg;
    const idx = Math.round(exactFrame) % total;

    // Subtle 3D perspective micro-glide (-4°..+4°) between consecutive crisp keyframes (zero ghosting!)
    let frac = exactFrame - Math.round(exactFrame);
    if (frac > 0.5) frac -= 1;
    if (frac < -0.5) frac += 1;
    const microYaw = -frac * 8.5;

    if (idx !== lastFrameIdx) {
      lastFrameIdx = idx;
      imgEl.src = frames[idx];
    }

    if (degInt !== lastShownDeg) {
      lastShownDeg = degInt;
      degBadge.textContent = `${degInt}° · 360° HD`;
      progressFill.style.width = `${((normDeg / 360) * 100).toFixed(1)}%`;
    }

    zoom += (targetZoom - zoom) * 0.14;
    imgEl.style.transform = `scale(${zoom.toFixed(3)}) rotateY(${microYaw.toFixed(2)}deg)`;
    if (Math.abs(zoom - 1) > 0.03) {
      zoomBadge.classList.remove('hidden');
      zoomBadge.textContent = `${zoom.toFixed(1)}×`;
    } else {
      zoomBadge.classList.add('hidden');
    }
  }

  function tick() {
    const now = performance.now();
    const dt = Math.min(0.05, (now - lastT) / 1000);
    lastT = now;

    if (autoRotate && !isDragging) {
      degFloat += dt * 44; // smooth ~8s per 360° revolution
    } else if (!isDragging && Math.abs(velocity) > 0.4) {
      degFloat += velocity * dt;
      velocity *= Math.pow(0.92, dt * 60);
    }

    renderFrame();
    rafId = requestAnimationFrame(tick);
  }
  rafId = requestAnimationFrame(tick);

  const onPointerDown = (e: PointerEvent) => {
    isDragging = true;
    autoRotate = false;
    velocity = 0;
    prevX = e.clientX;
    stage.style.cursor = 'grabbing';
    stage.setPointerCapture(e.pointerId);
  };

  const onPointerMove = (e: PointerEvent) => {
    if (!isDragging) return;
    const dx = e.clientX - prevX;
    prevX = e.clientX;
    const deltaDeg = dx * 0.58;
    degFloat -= deltaDeg;
    velocity = -deltaDeg * 30;
  };

  const onPointerUp = (e: PointerEvent) => {
    isDragging = false;
    stage.style.cursor = 'grab';
    if (stage.hasPointerCapture(e.pointerId)) stage.releasePointerCapture(e.pointerId);
  };

  const onWheel = (e: WheelEvent) => {
    e.preventDefault();
    targetZoom = Math.max(1, Math.min(2.6, targetZoom - e.deltaY * 0.0016));
  };

  stage.addEventListener('pointerdown', onPointerDown);
  stage.addEventListener('pointermove', onPointerMove);
  stage.addEventListener('pointerup', onPointerUp);
  stage.addEventListener('pointercancel', onPointerUp);
  stage.addEventListener('wheel', onWheel, { passive: false });

  return {
    resetView: () => {
      degFloat = 0;
      velocity = 0;
      targetZoom = 1;
      autoRotate = true;
    },
    toggleAutoRotate: () => {
      autoRotate = !autoRotate;
      return autoRotate;
    },
    dispose: () => {
      cancelAnimationFrame(rafId);
      stage.removeEventListener('pointerdown', onPointerDown);
      stage.removeEventListener('pointermove', onPointerMove);
      stage.removeEventListener('pointerup', onPointerUp);
      stage.removeEventListener('pointercancel', onPointerUp);
      stage.removeEventListener('wheel', onWheel);
    },
  };
}
