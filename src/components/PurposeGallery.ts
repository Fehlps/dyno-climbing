/**
 * DYNO. — True Three.js WebGL Curved Horizontal Scroll-Driven Purpose Gallery
 * Faithful adaptation of 21st.dev/@Jainil/components/image-gallery (VektorLabGallery)
 * for FULL-WIDTH HORIZONTAL slides:
 * - Continuous horizontal 3D ribbon of 6 full-bleed 16:9 planes driven smoothly by vertical scroll + inertia
 * - Smile-Band GLSL vertex curvature (rectilinear at center, panoramic concave curve toward edges)
 * - Liquid Glass-Rim Optical Bubble Refraction + RGB Chromatic Split directly in the fragment shader along left/right edges
 * - 7x5 staggered GLSL block-reveal as slides enter/exit
 * - Top-left scramble eyebrow + refined bottom-left editorial hierarchy + 1px progress rule & 01..06 jump pills
 */

import * as THREE from 'three';

export interface PurposeChapter {
  id: string;
  eyebrow: string;
  amberMetric?: string;
  title: string;
  description: string;
  imageUrl: string;
  imageAlt: string;
  uvOffset?: [number, number];
  uvZoom?: number;
}

export const PURPOSE_CHAPTERS: PurposeChapter[] = [
  {
    id: 'proposito',
    eyebrow: '01 · PROPÓSITO DYNO.',
    title: 'Do indoor ao outdoor.',
    description:
      'Equipamentos desenhados para acompanhar cada sessão, do aquecimento silencioso nos dedos ao movimento decisivo na rocha.',
    imageUrl: '/images/purpose-00-intro.jpg?v=2',
    imageAlt: 'Escalador em teto de arenito iluminado pelo pôr do sol',
  },
  {
    id: 'continuidade',
    eyebrow: '02 · CONTINUIDADE',
    title: 'Do ginásio para a rocha sem ruptura.',
    description:
      'A DYNO. nasceu de uma percepção simples: a escalada moderna não separa quem treina no ginásio de quem busca a rocha. O cuidado ao aquecer os dedos antes da sessão garante precisão quando o pé encontra um micro-reglete lá em cima.',
    imageUrl: '/images/purpose-01-continuidade.jpg?v=4',
    imageAlt: 'Escalador em movimento dinâmico no ginásio indoor',
  },
  {
    id: 'engenharia',
    eyebrow: '03 · ENGENHARIA LIMPA',
    title: 'Equipamento que trabalha a favor da sua anatomia.',
    description:
      'Projetamos cada sapatilha, hangboard e bloco portátil com engenharia limpa, madeira certificada e ajuste real, sem jargão intimidador. Do seu primeiro V0 ao próximo projeto, estamos juntos no movimento.',
    imageUrl: '/images/purpose-02-engenharia.jpg?v=2',
    imageAlt: 'Detalhe macro de sapatilha DYNO APEX PRO FIT',
  },
  {
    id: 'testado',
    eyebrow: '04 · VALIDAÇÃO EM CAMPO',
    title: '100% testado em ginásios e rocha brasileira.',
    description:
      'Cada composto de borracha, curvatura de solado e geometria de agarra passa por sessões reais em granito, arenito e paredes indoor no Brasil antes de entrar em produção.',
    imageUrl: '/images/purpose-03-testado.jpg?v=2',
    imageAlt: 'Escalador em teto negativo de rocha natural',
  },
  {
    id: 'cnc',
    eyebrow: '05 · PRECISÃO EM MADEIRA',
    title: 'Freijó maciço usinado em CNC com raio R6 anti-calos.',
    description:
      'Usinagem CNC de alta precisão em madeira freijó maciça certificada. O raio ergonômico R6 em todas as bordas protege a pele dos dedos em treinos frequentes de força e aquecimento.',
    imageUrl: '/images/purpose-04-cnc.jpg?v=2',
    imageAlt: 'Detalhe de usinagem CNC em madeira freijó maciça com bordas arredondadas R6',
  },
  {
    id: 'troca',
    eyebrow: '06 · AJUSTE SEM RISCO',
    title: 'Primeira troca grátis',
    description:
      'O encaixe exato da sapatilha muda a confiança em cada apoio. Experimente em casa com tranquilidade: se precisar ajustar a numeração, a primeira troca é gratuita e sem burocracia.',
    imageUrl: '/images/purpose-05-troca.jpg?v=2',
    imageAlt: 'Mãos abrindo a caixa preta DYNO. revelando a sapatilha DYNO APEX PRO FIT',
    uvOffset: [0.12, -0.02],
    uvZoom: 1.24,
  },
];

const SCRAMBLE_CHARS = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789·';

const VERT_SHADER = `
uniform float uHalfViewW;
uniform float uVelocity;
uniform float uCardOffset;
varying vec2 vUv;
varying float vScreenX;

void main() {
  vUv = uv;
  vec4 worldPos = modelMatrix * vec4(position, 1.0);

  // Normalized horizontal position across viewport (-1 = left edge, 0 = center, +1 = right edge)
  float u = worldPos.x / max(uHalfViewW, 0.001);
  vScreenX = u;

  // Smile-band curvature activates ONLY during slide transitions/scroll motion so the resting image fills 100% edge-to-edge without side cropping
  float motionAmt = clamp(abs(uCardOffset) * 1.35 + abs(uVelocity) * 1.9, 0.0, 1.0);
  float absU = clamp(abs(u), 0.0, 1.6);
  float curveZ = -pow(absU, 2.0) * (0.26 + abs(uVelocity) * 0.48) * motionAmt;
  float smileY = (uv.y - 0.5) * pow(absU, 2.0) * (0.10 + abs(uVelocity) * 0.14) * motionAmt;

  worldPos.z += curveZ;
  worldPos.y += smileY;

  gl_Position = projectionMatrix * viewMatrix * worldPos;
}
`;

const FRAG_SHADER = `
precision highp float;

uniform sampler2D uTexture;
uniform float uTexAspect;
uniform float uPlaneAspect;
uniform float uTime;
uniform float uVelocity;
uniform float uCardOffset; // distance of this card's center from viewport center
uniform vec2 uUvOffset;
uniform float uUvZoom;

varying vec2 vUv;
varying float vScreenX;

float hash21(vec2 p) {
  p = fract(p * vec2(234.34, 435.345));
  p += dot(p, p + 34.23);
  return fract(p.x * p.y);
}

vec2 coverUv(vec2 uv, float texAspect, float planeAspect) {
  vec2 res = uv;
  if (planeAspect > texAspect) {
    float scale = texAspect / planeAspect;
    res.y = (uv.y - 0.5) * scale + 0.5;
  } else {
    float scale = planeAspect / texAspect;
    res.x = (uv.x - 0.5) * scale + 0.5;
  }
  return res;
}

void main() {
  float absScreenX = abs(vScreenX);

  // Liquid Glass-Rim & Bubble-Light Refraction along left and right edges (strongest as cards pass edges)
  float glassZone = smoothstep(0.62, 1.02, absScreenX);
  float velBoost = clamp(abs(uVelocity) * 2.2, 0.0, 1.0);

  // Organic curved-glass bubble distortion near outer vertical rims
  float bubbleWave = sin(vUv.y * 8.0 + uTime * 1.4 + vScreenX * 4.0) * 0.012
                   + cos(vUv.y * 4.5 - uTime * 0.9) * 0.008;
  vec2 distortedUv = vUv;
  distortedUv.x += sign(vScreenX) * glassZone * (0.022 + bubbleWave + velBoost * 0.028);
  distortedUv.y += glassZone * bubbleWave * 1.35;

  vec2 uvBase = coverUv(distortedUv, uTexAspect, uPlaneAspect);
  uvBase = (uvBase - 0.5) / max(uUvZoom, 1.0) + 0.5 + uUvOffset;

  // Glass-Rim RGB Chromatic Refraction (horizontal split near edges & during scroll)
  float chromaShift = (glassZone * 0.014) + (velBoost * 0.009 * (0.3 + glassZone));
  vec2 uvR = clamp(uvBase + vec2(chromaShift, 0.0), 0.001, 0.999);
  vec2 uvG = clamp(uvBase, 0.001, 0.999);
  vec2 uvB = clamp(uvBase - vec2(chromaShift, 0.0), 0.001, 0.999);

  float r = texture2D(uTexture, uvR).r;
  float g = texture2D(uTexture, uvG).g;
  float b = texture2D(uTexture, uvB).b;
  vec3 col = vec3(r, g, b);

  // Luminous liquid-glass bubble refraction highlight along the left/right edges
  float bubbleGlow1 = exp(-pow((vUv.y - (0.32 + 0.16 * sin(uTime * 0.6))) * 3.8, 2.0));
  float bubbleGlow2 = exp(-pow((vUv.y - (0.72 + 0.14 * cos(uTime * 0.5))) * 3.4, 2.0));
  vec3 amberLight = vec3(0.988, 0.769, 0.294);  // #FCC44B
  vec3 violetGlass = vec3(0.298, 0.322, 0.988); // #4C52FC (soft glass refraction only)
  float rimLine = smoothstep(0.84, 0.99, absScreenX);
  col += glassZone * (amberLight * bubbleGlow1 * 0.22 + violetGlass * bubbleGlow2 * 0.16);
  col += rimLine * vec3(1.0, 0.95, 0.85) * (0.14 + velBoost * 0.14);

  // 7x5 Staggered Block-Reveal Shader when slide enters from off-center
  vec2 grid = vec2(7.0, 5.0);
  vec2 cell = floor(vUv * grid);
  float cellRand = hash21(cell + vec2(3.1, 7.7));
  float revealEdge = smoothstep(0.32, 1.05, abs(uCardOffset));
  float blockMask = smoothstep(revealEdge - 0.18, revealEdge + 0.06, cellRand);
  col = mix(col * 0.28, col, mix(1.0, blockMask, revealEdge * 0.85));

  // Subtle dark rim vignette between adjacent full-width slides
  float edgeSeam = smoothstep(0.0, 0.035, vUv.x) * smoothstep(0.0, 0.035, 1.0 - vUv.x);
  col *= mix(0.55, 1.0, edgeSeam);

  gl_FragColor = vec4(col, 1.0);
}
`;

export function mountPurposeGallery(section: HTMLElement): () => void {
  const canvasHost = section.querySelector<HTMLElement>('#purpose-webgl-host');
  const eyebrowEl = section.querySelector<HTMLElement>('#purpose-eyebrow');
  const counterEl = section.querySelector<HTMLElement>('#purpose-counter');
  const metricEl = section.querySelector<HTMLElement>('#purpose-metric');
  const titleEl = section.querySelector<HTMLElement>('#purpose-title');
  const descEl = section.querySelector<HTMLElement>('#purpose-desc');
  const tickEl = section.querySelector<HTMLElement>('#purpose-progress-tick');
  const navHost = section.querySelector<HTMLElement>('#purpose-chapter-dots');

  if (!canvasHost || !eyebrowEl || !titleEl || !descEl) {
    return () => {};
  }

  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  const total = PURPOSE_CHAPTERS.length;

  // Build clickable 01..06 chapter jump pills
  if (navHost) {
    navHost.innerHTML = PURPOSE_CHAPTERS.map(
      (ch, idx) => `
        <button
          type="button"
          data-jump-chapter="${idx}"
          aria-label="Ir para ${ch.eyebrow}"
          class="purpose-dot-btn h-8 px-2.5 rounded-md text-[11px] font-mono tracking-wider transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B] ${
            idx === 0
              ? 'bg-[#FCC44B] text-[#18181B] font-bold'
              : 'bg-white/10 text-white/70 hover:bg-white/20 hover:text-white'
          }"
        >
          0${idx + 1}
        </button>
      `
    ).join('');
  }
  const dotBtns = navHost ? Array.from(navHost.querySelectorAll<HTMLButtonElement>('[data-jump-chapter]')) : [];

  // ---- Three.js WebGL Curved Horizontal Ribbon Setup ----
  const renderer = new THREE.WebGLRenderer({
    antialias: true,
    alpha: false,
    powerPreference: 'high-performance',
  });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.75));
  renderer.setClearColor(0x0b0b0d, 1);
  renderer.domElement.className = 'w-full h-full block';
  renderer.domElement.setAttribute('aria-hidden', 'true');
  canvasHost.innerHTML = '';
  canvasHost.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const fov = 45;
  const camera = new THREE.PerspectiveCamera(fov, 16 / 9, 0.1, 100);
  camera.position.set(0, 0, 2.41421356); // 1 / tan(22.5deg) -> visible height at z=0 is exactly 2.0

  const loader = new THREE.TextureLoader();
  const materials: THREE.ShaderMaterial[] = [];
  const meshes: THREE.Mesh[] = [];
  const baseGeo = new THREE.PlaneGeometry(1, 1, 48, 24);

  PURPOSE_CHAPTERS.forEach((ch) => {
    const tex = loader.load(ch.imageUrl, (loaded) => {
      const img = loaded.image as HTMLImageElement | undefined;
      if (img && img.naturalWidth && img.naturalHeight) {
        mat.uniforms.uTexAspect.value = img.naturalWidth / img.naturalHeight;
      }
      loaded.minFilter = THREE.LinearFilter;
      loaded.magFilter = THREE.LinearFilter;
      loaded.generateMipmaps = false;
      loaded.needsUpdate = true;
    });
    tex.colorSpace = THREE.SRGBColorSpace;

    const mat = new THREE.ShaderMaterial({
      vertexShader: VERT_SHADER,
      fragmentShader: FRAG_SHADER,
      uniforms: {
        uTexture: { value: tex },
        uTexAspect: { value: 16 / 9 },
        uPlaneAspect: { value: 16 / 9 },
        uHalfViewW: { value: 1.7778 },
        uTime: { value: 0 },
        uVelocity: { value: 0 },
        uCardOffset: { value: 0 },
        uUvOffset: { value: new THREE.Vector2(ch.uvOffset?.[0] ?? 0, ch.uvOffset?.[1] ?? 0) },
        uUvZoom: { value: ch.uvZoom ?? 1.0 },
      },
    });
    const mesh = new THREE.Mesh(baseGeo, mat);
    scene.add(mesh);
    materials.push(mat);
    meshes.push(mesh);
  });

  let viewW = 3.5556;
  let pitch = 3.62;

  const resize = () => {
    const rect = canvasHost.getBoundingClientRect();
    const w = Math.max(1, Math.floor(rect.width));
    const h = Math.max(1, Math.floor(rect.height));
    const aspect = w / h;
    renderer.setSize(w, h, false);
    camera.aspect = aspect;
    camera.updateProjectionMatrix();

    const viewH = 2.0;
    viewW = viewH * aspect;
    const isMobileFrame = w < 768;
    pitch = viewW * 1.04; // Full-width horizontal cards with 4% overscan so edges never clip

    meshes.forEach((mesh, i) => {
      const ch = PURPOSE_CHAPTERS[i];
      mesh.scale.set(viewW * 1.03, viewH * 1.03, 1);
      materials[i].uniforms.uPlaneAspect.value = aspect;
      materials[i].uniforms.uHalfViewW.value = viewW * 0.5;
      // On mobile landscape stage, keep framing naturally centered without desktop horizontal offset
      materials[i].uniforms.uUvOffset.value.set(
        isMobileFrame ? (ch.uvOffset?.[0] ?? 0) * 0.45 : (ch.uvOffset?.[0] ?? 0),
        isMobileFrame ? 0 : (ch.uvOffset?.[1] ?? 0)
      );
      materials[i].uniforms.uUvZoom.value = isMobileFrame ? 1.0 : (ch.uvZoom ?? 1.0);
    });
  };

  const ro = new ResizeObserver(() => resize());
  ro.observe(canvasHost);
  resize();

  // ---- HUD & Scramble Text State ----
  let activeIdx = -1;
  let scrambleRaf = 0;

  function scrambleText(el: HTMLElement, target: string) {
    cancelAnimationFrame(scrambleRaf);
    if (reducedMotion) {
      el.textContent = target;
      return;
    }
    const start = performance.now();
    const duration = 340;
    const step = (now: number) => {
      const p = Math.min(1, (now - start) / duration);
      const revealed = Math.floor(p * target.length);
      let out = '';
      for (let i = 0; i < target.length; i++) {
        if (i < revealed || target[i] === ' ') out += target[i];
        else out += SCRAMBLE_CHARS[Math.floor(Math.random() * SCRAMBLE_CHARS.length)];
      }
      el.textContent = out;
      if (p < 1) scrambleRaf = requestAnimationFrame(step);
      else el.textContent = target;
    };
    scrambleRaf = requestAnimationFrame(step);
  }

  function setChapterHUD(idx: number, animate: boolean) {
    const clamped = Math.max(0, Math.min(total - 1, idx));
    if (clamped === activeIdx) return;
    const isInitial = activeIdx === -1;
    activeIdx = clamped;
    const ch = PURPOSE_CHAPTERS[clamped];

    if (animate && !isInitial) scrambleText(eyebrowEl!, ch.eyebrow);
    else eyebrowEl!.textContent = ch.eyebrow;

    if (counterEl) counterEl.textContent = `0${clamped + 1} / 0${total}`;

    if (metricEl) {
      if (ch.amberMetric) {
        metricEl.textContent = ch.amberMetric;
        metricEl.classList.remove('hidden');
      } else {
        metricEl.textContent = '';
        metricEl.classList.add('hidden');
      }
    }

    titleEl!.textContent = ch.title;
    descEl!.textContent = ch.description;

    dotBtns.forEach((btn, i) => {
      const active = i === clamped;
      btn.className = `purpose-dot-btn h-8 px-2.5 rounded-md text-[11px] font-mono tracking-wider transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-[#FCC44B] ${
        active
          ? 'bg-[#FCC44B] text-[#18181B] font-bold'
          : 'bg-white/10 text-white/70 hover:bg-white/20 hover:text-white'
      }`;
      btn.setAttribute('aria-current', active ? 'step' : 'false');
    });
  }

  // Click chapter pills -> smooth scroll right into the center of that slide's dwell plateau
  const jumpToChapter = (targetIdx: number) => {
    const clamped = Math.max(0, Math.min(total - 1, targetIdx));
    const rect = section.getBoundingClientRect();
    const sectionTop = window.scrollY + rect.top;
    const scrollable = Math.max(1, section.offsetHeight - window.innerHeight);
    const startPad = 0.08;
    const endPad = 0.18;
    const activeSpan = 1 - startPad - endPad;
    const targetP =
      clamped === 0
        ? 0.03
        : clamped === total - 1
          ? 0.90
          : startPad + (clamped / (total - 1)) * activeSpan;
    window.scrollTo({
      top: sectionTop + scrollable * targetP,
      behavior: reducedMotion ? 'auto' : 'smooth',
    });
  };

  dotBtns.forEach((btn) => {
    btn.addEventListener('click', () => jumpToChapter(Number(btn.dataset.jumpChapter)));
  });

  // Touch horizontal swipe on Purpose Gallery stage (left/right switches chapter)
  const stageEl = section.querySelector<HTMLElement>('#purpose-gallery-stage');
  if (stageEl) {
    let sx = 0;
    let sy = 0;
    stageEl.addEventListener('touchstart', (e) => {
      sx = e.touches[0].clientX;
      sy = e.touches[0].clientY;
    }, { passive: true });
    stageEl.addEventListener('touchend', (e) => {
      const dx = e.changedTouches[0].clientX - sx;
      const dy = e.changedTouches[0].clientY - sy;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.2) {
        jumpToChapter(dx < 0 ? activeIdx + 1 : activeIdx - 1);
      }
    }, { passive: true });
  }

  // ---- Scroll-Driven Inertial Ribbon Loop ----
  let targetScroll = 0;
  let curScroll = 0;
  let isVisible = true;
  let disposed = false;
  let rafId = 0;
  const startTime = performance.now();

  // Smoothstep dwell plateau:
  // - 0.00..0.08 holds Slide 01 centered
  // - 0.08..0.82 transitions through Slides 01..06 with per-slide reading pause
  // - 0.82..1.00 holds Slide 06 centered (~93vh dwell) before releasing into the footer!
  const mapScrollWithDwell = (rawProgress: number): number => {
    const segments = total - 1;
    if (segments <= 0) return 0;
    const startPad = 0.08;
    const endPad = 0.18;
    if (rawProgress <= startPad) return 0;
    if (rawProgress >= 1 - endPad) return segments;

    const norm = (rawProgress - startPad) / (1 - startPad - endPad);
    const scaled = norm * segments;
    const segIdx = Math.min(segments - 1, Math.floor(scaled));
    const local = scaled - segIdx;
    const dwellStart = 0.24;
    const dwellEnd = 0.76;
    if (local <= dwellStart) return segIdx;
    if (local >= dwellEnd) return segIdx + 1;
    const t = (local - dwellStart) / (dwellEnd - dwellStart);
    const smooth = t * t * (3 - 2 * t);
    return segIdx + smooth;
  };

  const readScrollTarget = () => {
    const rect = section.getBoundingClientRect();
    const scrollable = Math.max(1, section.offsetHeight - window.innerHeight);
    const rawProgress = Math.max(0, Math.min(1, -rect.top / scrollable));
    targetScroll = mapScrollWithDwell(rawProgress);
    if (tickEl) {
      tickEl.style.left = `${(rawProgress * 100).toFixed(2)}%`;
    }
  };

  const renderLoop = (now: number) => {
    if (disposed || !isVisible) return;
    readScrollTarget();

    const ease = reducedMotion ? 1.0 : 0.095;
    const prevScroll = curScroll;
    curScroll += (targetScroll - curScroll) * ease;
    const velocity = curScroll - prevScroll;
    const elapsed = (now - startTime) * 0.001;

    const nearestIdx = Math.round(curScroll);
    setChapterHUD(nearestIdx, true);

    for (let i = 0; i < total; i++) {
      const offset = i - curScroll;
      meshes[i].position.x = offset * pitch;
      const u = materials[i].uniforms;
      u.uTime.value = reducedMotion ? 0 : elapsed;
      u.uVelocity.value = velocity * 6.5;
      u.uCardOffset.value = offset;
    }

    renderer.render(scene, camera);
    rafId = requestAnimationFrame(renderLoop);
  };

  const io = new IntersectionObserver(
    (entries) => {
      isVisible = Boolean(entries[0]?.isIntersecting);
      if (isVisible && !disposed) {
        cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(renderLoop);
      } else {
        cancelAnimationFrame(rafId);
      }
    },
    { threshold: 0.01 }
  );
  io.observe(section);

  setChapterHUD(0, false);
  readScrollTarget();
  curScroll = targetScroll;
  rafId = requestAnimationFrame(renderLoop);

  return () => {
    disposed = true;
    cancelAnimationFrame(rafId);
    cancelAnimationFrame(scrambleRaf);
    io.disconnect();
    ro.disconnect();
    baseGeo.dispose();
    materials.forEach((m) => {
      const tex = m.uniforms.uTexture.value as THREE.Texture | null;
      tex?.dispose();
      m.dispose();
    });
    renderer.dispose();
    canvasHost.innerHTML = '';
  };
}
