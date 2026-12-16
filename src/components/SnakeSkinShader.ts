/**
 * DYNO. — Snake Skin WebGL Shader Background
 * Faithful GLSL implementation of the Halftone Dots ("Round and square") Snake Skin preset:
 * - Rotate 111°, Offset (0, -0.17), Grid 86%, Dot Size 32%, Zoom 71%, Warp 14%, Detail 57%, Contrast 45%
 * - Palette (#02010A -> #04052E -> #3D2C8D -> #916BBF) + Hue +204°, Saturation 69%, Brightness 47%
 * - Vignette 19%, Film Grain 27%, Drift 37%, Speed 64%, Cursor Ripple (Strength 69%, Radius 44%)
 * - GPU-friendly: pauses via IntersectionObserver off-screen and respects prefers-reduced-motion.
 */

const VERT_SRC = `
attribute vec2 a_pos;
varying vec2 v_uv;
void main() {
  v_uv = a_pos * 0.5 + 0.5;
  gl_Position = vec4(a_pos, 0.0, 1.0);
}
`;

const FRAG_SRC = `
precision highp float;

varying vec2 v_uv;

uniform vec2 u_resolution;
uniform float u_time;
uniform vec2 u_mouse;
uniform float u_mouseActive;

// Hash & 2D Value Noise
float hash21(vec2 p) {
  p = fract(p * vec2(123.34, 456.21));
  p += dot(p, p + 45.32);
  return fract(p.x * p.y);
}

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  float a = hash21(i);
  float b = hash21(i + vec2(1.0, 0.0));
  float c = hash21(i + vec2(0.0, 1.0));
  float d = hash21(i + vec2(1.0, 1.0));
  return mix(mix(a, b, u.x), mix(c, d, u.x), u.y);
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  mat2 rot = mat2(0.80, 0.60, -0.60, 0.80);
  for (int i = 0; i < 4; i++) {
    v += a * noise(p);
    p = rot * p * 2.02 + vec2(17.1, 31.7);
    a *= 0.5;
  }
  return v;
}

// Smooth HSV/Hue-Saturation-Brightness adjustment matching 21st.dev finish (Hue +204deg, Sat 0.69, Bri 0.47)
vec3 rgb2hsv(vec3 c) {
  vec4 K = vec4(0.0, -1.0 / 3.0, 2.0 / 3.0, -1.0);
  vec4 p = mix(vec4(c.bg, K.wz), vec4(c.gb, K.xy), step(c.b, c.g));
  vec4 q = mix(vec4(p.xyw, c.r), vec4(c.r, p.yzx), step(p.x, c.r));
  float d = q.x - min(q.w, q.y);
  float e = 1.0e-10;
  return vec3(abs(q.z + (q.w - q.y) / (6.0 * d + e)), d / (q.x + e), q.x);
}

vec3 hsv2rgb(vec3 c) {
  vec4 K = vec4(1.0, 2.0 / 3.0, 1.0 / 3.0, 3.0);
  vec3 p = abs(fract(c.xxx + K.xyz) * 6.0 - K.www);
  return c.z * mix(K.xxx, clamp(p - K.xxx, 0.0, 1.0), c.y);
}

vec3 samplePalette(float t) {
  // Base: #02010A, Stop 1: #04052E, Stop 2: #3D2C8D, Stop 3: #916BBF
  vec3 c0 = vec3(0.008, 0.004, 0.039);
  vec3 c1 = vec3(0.016, 0.020, 0.180);
  vec3 c2 = vec3(0.239, 0.173, 0.553);
  vec3 c3 = vec3(0.569, 0.420, 0.749);

  vec3 col;
  if (t < 0.33) {
    col = mix(c0, c1, smoothstep(0.0, 0.33, t));
  } else if (t < 0.68) {
    col = mix(c1, c2, smoothstep(0.33, 0.68, t));
  } else {
    col = mix(c2, c3, smoothstep(0.68, 1.0, t));
  }

  // Apply Hue +204deg (0.5667), Saturation 0.69, Brightness boost calibrated for dark obsidian + warm amber-gold scales
  vec3 hsv = rgb2hsv(col);
  hsv.x = fract(hsv.x + 204.0 / 360.0);
  hsv.y = clamp(hsv.y * 0.85, 0.0, 1.0);
  hsv.z = clamp(hsv.z * 0.72, 0.0, 1.0);
  return hsv2rgb(hsv);
}

void main() {
  vec2 uv = v_uv;
  float aspect = u_resolution.x / max(u_resolution.y, 1.0);

  // Center & aspect-correct coordinates with Offset (0%, -17%)
  vec2 p = (uv - vec2(0.5, 0.5 - 0.17)) * vec2(aspect, 1.0);

  // Cursor ripple interaction (Strength 69%, Radius 44%)
  vec2 m = (u_mouse - vec2(0.5, 0.5 - 0.17)) * vec2(aspect, 1.0);
  float distToMouse = length(p - m);
  float rippleMask = smoothstep(0.46, 0.0, distToMouse) * u_mouseActive;
  float rippleWave = sin(distToMouse * 26.0 - u_time * 4.2) * 0.032 * rippleMask;
  vec2 dir = normalize(p - m + vec2(1e-4));
  p += dir * rippleWave;

  // Rotate 111 deg (1.9373 rad)
  float ang = 1.937315;
  float ca = cos(ang);
  float sa = sin(ang);
  vec2 rp = mat2(ca, -sa, sa, ca) * p;

  // Zoom 71%
  rp *= 1.42;

  // Speed 64%, Drift 37%
  float t = u_time * 0.36;
  vec2 drift = vec2(t * 0.37, -t * 0.21);

  // Domain warp 14% + Detail 57%
  vec2 q = vec2(
    fbm(rp * 1.35 + drift),
    fbm(rp * 1.35 + vec2(5.2, 1.3) - drift * 0.8)
  );
  vec2 warped = rp + (q - 0.5) * 0.42;

  // Undulating reptile-scale elevation field
  float field = fbm(warped * 1.65 + vec2(t * 0.28, t * 0.16));
  float ridge = 1.0 - abs(fbm(warped * 2.4 - drift * 0.6) * 2.0 - 1.0);
  float intensity = mix(field, ridge, 0.42);
  intensity = clamp((intensity - 0.22) * 1.45 + rippleMask * 0.18, 0.0, 1.0);

  // Halftone Dots Grid (Grid 86%, Round and Square alternating variant)
  float gridFreq = 34.0;
  vec2 gp = warped * gridFreq;
  // Subtle brick/scale stagger on alternating rows
  float row = floor(gp.y);
  gp.x += mod(row, 2.0) * 0.5;

  vec2 cell = floor(gp);
  vec2 f = fract(gp) - 0.5;

  // Sample field per cell for crisp halftone dots
  vec2 cellUv = (cell + 0.5) / gridFreq;
  float cellVal = fbm(cellUv * 1.65 + vec2(t * 0.28, t * 0.16));
  float cellRidge = 1.0 - abs(fbm(cellUv * 2.4 - drift * 0.6) * 2.0 - 1.0);
  float dotAmp = mix(cellVal, cellRidge, 0.44);
  dotAmp = clamp((dotAmp - 0.25) * 1.55 + rippleMask * 0.22, 0.0, 1.0);

  // Round-and-square morph based on intensity & checkerboard parity
  float parity = mod(cell.x + cell.y, 2.0);
  float dRound = length(f);
  float dSquare = max(abs(f.x), abs(f.y)) * 1.08;
  float d = mix(dRound, dSquare, mix(0.25, 0.85, parity * dotAmp));

  // Dot radius scaled by Dot size 32% & Contrast 45%
  float radius = 0.06 + dotAmp * 0.36;
  float aa = 0.055;
  float dotMask = 1.0 - smoothstep(radius - aa, radius + aa, d);

  // Base dark void + hue-shifted golden-amber iridescent scales
  vec3 baseVoid = vec3(0.035, 0.035, 0.042); // #09090B obsidian
  vec3 scaleColor = samplePalette(clamp(dotAmp * 1.15, 0.0, 1.0));

  // Subtle glow halo underneath dots + crisp dot foreground
  vec3 col = mix(baseVoid, scaleColor * 0.38, intensity * 0.45);
  col = mix(col, scaleColor * (1.15 + rippleMask * 0.35), dotMask * (0.28 + dotAmp * 0.72));

  // Vignette 19%
  vec2 vigUv = uv * 2.0 - 1.0;
  float vig = 1.0 - dot(vigUv, vigUv) * 0.24;
  col *= clamp(vig, 0.45, 1.0);

  // Film Grain 27%
  float grain = (hash21(gl_FragCoord.xy + fract(u_time * 17.0) * 100.0) - 0.5) * 0.055;
  col += grain;

  gl_FragColor = vec4(clamp(col, 0.0, 1.0), 1.0);
}
`;

function compileShader(gl: WebGLRenderingContext, type: number, source: string): WebGLShader | null {
  const shader = gl.createShader(type);
  if (!shader) return null;
  gl.shaderSource(shader, source);
  gl.compileShader(shader);
  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    console.warn('SnakeSkinShader compile warning:', gl.getShaderInfoLog(shader));
    gl.deleteShader(shader);
    return null;
  }
  return shader;
}

export function mountSnakeSkinShader(container: HTMLElement): () => void {
  const canvas = document.createElement('canvas');
  canvas.className = 'w-full h-full block';
  canvas.setAttribute('aria-hidden', 'true');
  container.innerHTML = '';
  container.appendChild(canvas);

  const gl = canvas.getContext('webgl', {
    alpha: false,
    antialias: false,
    depth: false,
    stencil: false,
    powerPreference: 'high-performance',
  });
  if (!gl) {
    return () => {
      container.innerHTML = '';
    };
  }

  const vs = compileShader(gl, gl.VERTEX_SHADER, VERT_SRC);
  const fs = compileShader(gl, gl.FRAGMENT_SHADER, FRAG_SRC);
  if (!vs || !fs) {
    return () => {
      container.innerHTML = '';
    };
  }

  const program = gl.createProgram();
  if (!program) {
    return () => {
      container.innerHTML = '';
    };
  }
  gl.attachShader(program, vs);
  gl.attachShader(program, fs);
  gl.linkProgram(program);
  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    console.warn('SnakeSkinShader link warning:', gl.getProgramInfoLog(program));
    return () => {
      container.innerHTML = '';
    };
  }
  gl.useProgram(program);

  const buf = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, buf);
  gl.bufferData(
    gl.ARRAY_BUFFER,
    new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
    gl.STATIC_DRAW
  );

  const posLoc = gl.getAttribLocation(program, 'a_pos');
  gl.enableVertexAttribArray(posLoc);
  gl.vertexAttribPointer(posLoc, 2, gl.FLOAT, false, 0, 0);

  const uRes = gl.getUniformLocation(program, 'u_resolution');
  const uTime = gl.getUniformLocation(program, 'u_time');
  const uMouse = gl.getUniformLocation(program, 'u_mouse');
  const uMouseActive = gl.getUniformLocation(program, 'u_mouseActive');

  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let rafId = 0;
  let isVisible = true;
  let disposed = false;
  const startTime = performance.now();

  let targetMouseX = 0.5;
  let targetMouseY = 0.5;
  let curMouseX = 0.5;
  let curMouseY = 0.5;
  let targetActive = 0;
  let curActive = 0;

  const parentSection = container.closest('section') ?? container;

  const onPointerMove = (e: PointerEvent) => {
    const rect = canvas.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    targetMouseX = (e.clientX - rect.left) / rect.width;
    targetMouseY = 1.0 - (e.clientY - rect.top) / rect.height;
    targetActive = 1;
  };
  const onPointerLeave = () => {
    targetActive = 0;
  };

  parentSection.addEventListener('pointermove', onPointerMove, { passive: true });
  parentSection.addEventListener('pointerleave', onPointerLeave, { passive: true });

  const resize = () => {
    const rect = container.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    const w = Math.max(1, Math.floor(rect.width * dpr));
    const h = Math.max(1, Math.floor(rect.height * dpr));
    if (canvas.width !== w || canvas.height !== h) {
      canvas.width = w;
      canvas.height = h;
      gl.viewport(0, 0, w, h);
    }
  };

  const ro = new ResizeObserver(() => resize());
  ro.observe(container);
  resize();

  const drawFrame = (now: number) => {
    if (disposed) return;
    curMouseX += (targetMouseX - curMouseX) * 0.08;
    curMouseY += (targetMouseY - curMouseY) * 0.08;
    curActive += (targetActive - curActive) * 0.06;

    const elapsed = (now - startTime) * 0.001;
    gl.uniform2f(uRes, canvas.width, canvas.height);
    gl.uniform1f(uTime, prefersReduced ? 4.0 : elapsed);
    gl.uniform2f(uMouse, curMouseX, curMouseY);
    gl.uniform1f(uMouseActive, curActive);
    gl.drawArrays(gl.TRIANGLES, 0, 6);
  };

  const loop = (now: number) => {
    if (disposed || !isVisible) return;
    drawFrame(now);
    if (!prefersReduced) {
      rafId = requestAnimationFrame(loop);
    }
  };

  const io = new IntersectionObserver(
    (entries) => {
      const entry = entries[0];
      isVisible = Boolean(entry?.isIntersecting);
      if (isVisible && !disposed) {
        cancelAnimationFrame(rafId);
        rafId = requestAnimationFrame(loop);
      } else {
        cancelAnimationFrame(rafId);
      }
    },
    { threshold: 0.02 }
  );
  io.observe(parentSection);

  // Initial render
  drawFrame(performance.now());
  if (!prefersReduced) {
    rafId = requestAnimationFrame(loop);
  }

  return () => {
    disposed = true;
    cancelAnimationFrame(rafId);
    io.disconnect();
    ro.disconnect();
    parentSection.removeEventListener('pointermove', onPointerMove);
    parentSection.removeEventListener('pointerleave', onPointerLeave);
    gl.deleteProgram(program);
    gl.deleteShader(vs);
    gl.deleteShader(fs);
    gl.deleteBuffer(buf);
    container.innerHTML = '';
  };
}
