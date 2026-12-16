import * as THREE from 'three';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { RoomEnvironment } from 'three/examples/jsm/environments/RoomEnvironment.js';
import type { Model3DType } from '../data/products';

export interface Viewer3DHandle {
  resetView: () => void;
  toggleAutoRotate: () => boolean;
  dispose: () => void;
}

function getModelConfig(modelType: Model3DType): { url: string; scale: number } {
  if (modelType === 'shoe-apex') {
    return { url: '/models/dyno-shoe.glb', scale: 1.15 };
  }
  if (modelType === 'hangboard-monolith') {
    return { url: '/models/dyno-hangboard.glb', scale: 0.94 };
  }
  return { url: '/models/dyno-fingerboard.glb', scale: 1.35 };
}

function setupStudioLights(scene: THREE.Scene) {
  scene.add(new THREE.AmbientLight(0xffffff, 0.35));

  // Main overhead/front-right softbox key light
  const key = new THREE.DirectionalLight(0xfffaf2, 2.3);
  key.position.set(3.8, 5.5, 4.8);
  scene.add(key);

  // Cool architectural fill light from opposite side
  const fill = new THREE.DirectionalLight(0xd6e2ff, 0.95);
  fill.position.set(-4.8, 2.2, 3.6);
  scene.add(fill);

  // Warm amber-tinted studio rim light to carve out matte black rubber edges
  const rim = new THREE.PointLight(0xfcc44b, 3.2, 16);
  rim.position.set(-2.4, 2.8, -3.8);
  scene.add(rim);

  // Subtle floor bounce
  const bounce = new THREE.DirectionalLight(0xa1a8b8, 0.45);
  bounce.position.set(0, -4.5, 1.5);
  scene.add(bounce);
}

function createFreijoWoodTexture(darker = false): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  if (ctx) {
    ctx.fillStyle = darker ? '#704523' : '#A66F3E';
    ctx.fillRect(0, 0, 512, 512);
    for (let y = 0; y < 512; y += 2) {
      const wave = Math.sin(y * 0.045) * 14 + Math.cos(y * 0.11) * 6;
      const alpha = 0.08 + (Math.sin(y * 0.09 + wave * 0.1) + 1) * 0.09;
      ctx.fillStyle = darker ? `rgba(42, 22, 8, ${alpha})` : `rgba(88, 48, 18, ${alpha})`;
      ctx.fillRect(0, y, 512, 2);
    }
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.colorSpace = THREE.SRGBColorSpace;
  return tex;
}

function createMicroGrainBump(scale = 28, repeat = 10): THREE.CanvasTexture {
  const c = document.createElement('canvas');
  c.width = 512;
  c.height = 512;
  const ctx = c.getContext('2d');
  if (ctx) {
    const img = ctx.createImageData(512, 512);
    for (let i = 0; i < img.data.length; i += 4) {
      const v = 114 + Math.floor(Math.random() * scale);
      img.data[i] = v;
      img.data[i + 1] = v;
      img.data[i + 2] = v;
      img.data[i + 3] = 255;
    }
    ctx.putImageData(img, 0, 0);
  }
  const tex = new THREE.CanvasTexture(c);
  tex.wrapS = THREE.RepeatWrapping;
  tex.wrapT = THREE.RepeatWrapping;
  tex.repeat.set(repeat, repeat);
  return tex;
}

function applyProductMaterials(root: THREE.Object3D, modelType: Model3DType, maxAnisotropy: number) {
  if (modelType === 'shoe-apex') {
    root.traverse((child) => {
      if (!(child as THREE.Mesh).isMesh) return;
      const mesh = child as THREE.Mesh;
      const mats = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
      mats.forEach((m) => {
        if (!(m instanceof THREE.MeshStandardMaterial)) return;
        if (m.map) {
          m.color.set('#ffffff');
          m.map.colorSpace = THREE.SRGBColorSpace;
          m.map.anisotropy = maxAnisotropy;
        }
        if (m.roughnessMap) {
          m.roughnessMap.anisotropy = maxAnisotropy;
        }
        if (m.normalMap) {
          m.normalMap.anisotropy = maxAnisotropy;
          m.normalScale.set(1.35, 1.35);
        }
        m.envMapIntensity = 0.42;
        m.needsUpdate = true;
      });
    });
    return;
  }

  const woodBump = createMicroGrainBump(18, 6);
  const mainWood = new THREE.MeshStandardMaterial({
    map: createFreijoWoodTexture(false),
    bumpMap: woodBump,
    bumpScale: 0.006,
    roughness: 0.56,
    metalness: 0.03,
  });
  const backWood = new THREE.MeshStandardMaterial({
    map: createFreijoWoodTexture(true),
    bumpMap: woodBump,
    bumpScale: 0.006,
    roughness: 0.64,
    metalness: 0.03,
  });

  root.traverse((child) => {
    if ((child as THREE.Mesh).isMesh) {
      const mesh = child as THREE.Mesh;
      const n = mesh.name.toLowerCase();
      if (n.includes('backplate')) mesh.material = backWood;
      else if (n.includes('wood') || n.includes('cube') || n.includes('geometry')) mesh.material = mainWood;
    }
  });
}

// ============================================================================
// PRODUCT DETAIL 3D VIEWER (STUDIO IBL + DRACO ULTRA-HIGH-POLY + 360° ORBIT)
// ============================================================================
export function mountProductViewer3D(container: HTMLElement, modelType: Model3DType): Viewer3DHandle {
  container.innerHTML = '';
  const width = container.clientWidth || 640;
  const height = container.clientHeight || 480;

  const scene = new THREE.Scene();
  const camera = new THREE.PerspectiveCamera(34, width / height, 0.1, 100);
  camera.position.set(0, 0.28, 4.4);

  const renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  renderer.setSize(width, height);
  renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.88;
  container.appendChild(renderer.domElement);

  // Photorealistic studio softbox reflections (100% built-in RoomEnvironment, zero cost)
  const pmrem = new THREE.PMREMGenerator(renderer);
  const envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environment = envTex;

  setupStudioLights(scene);

  const pivot = new THREE.Group();
  scene.add(pivot);

  const dracoLoader = new DRACOLoader();
  dracoLoader.setDecoderPath('/draco/gltf/');

  const cfg = getModelConfig(modelType);
  const loader = new GLTFLoader();
  loader.setDRACOLoader(dracoLoader);
  loader.load(cfg.url, (gltf) => {
    const model = gltf.scene;
    model.scale.setScalar(cfg.scale);
    applyProductMaterials(model, modelType, renderer.capabilities.getMaxAnisotropy());
    pivot.add(model);
  });

  const floorGeo = new THREE.CircleGeometry(1.8, 64);
  floorGeo.rotateX(-Math.PI / 2);
  const floorMat = new THREE.MeshBasicMaterial({ color: 0x000000, transparent: true, opacity: 0.22 });
  const floor = new THREE.Mesh(floorGeo, floorMat);
  floor.position.y = -0.82;
  scene.add(floor);

  let isDragging = false;
  let prevX = 0;
  let prevY = 0;
  let autoRotate = !window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  let targetRotY = -0.42;
  let targetRotX = 0.1;
  let targetZ = 4.4;

  const dom = renderer.domElement;
  dom.style.cursor = 'grab';
  dom.style.touchAction = 'none';

  const onPointerDown = (e: PointerEvent) => {
    isDragging = true;
    autoRotate = false;
    prevX = e.clientX;
    prevY = e.clientY;
    dom.style.cursor = 'grabbing';
    dom.setPointerCapture(e.pointerId);
  };
  const onPointerMove = (e: PointerEvent) => {
    if (!isDragging) return;
    targetRotY += (e.clientX - prevX) * 0.01;
    targetRotX = Math.max(-0.9, Math.min(0.9, targetRotX + (e.clientY - prevY) * 0.008));
    prevX = e.clientX;
    prevY = e.clientY;
  };
  const onPointerUp = (e: PointerEvent) => {
    isDragging = false;
    dom.style.cursor = 'grab';
    if (dom.hasPointerCapture(e.pointerId)) dom.releasePointerCapture(e.pointerId);
  };
  const onWheel = (e: WheelEvent) => {
    e.preventDefault();
    targetZ = Math.max(2.3, Math.min(6.4, targetZ + e.deltaY * 0.0025));
  };

  dom.addEventListener('pointerdown', onPointerDown);
  dom.addEventListener('pointermove', onPointerMove);
  dom.addEventListener('pointerup', onPointerUp);
  dom.addEventListener('wheel', onWheel, { passive: false });

  const onResize = () => {
    const w = container.clientWidth || 640;
    const h = container.clientHeight || 480;
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h);
  };
  window.addEventListener('resize', onResize);

  let rafId = 0;
  const animate = () => {
    rafId = requestAnimationFrame(animate);
    if (autoRotate) targetRotY += 0.0055;
    pivot.rotation.y += (targetRotY - pivot.rotation.y) * 0.1;
    pivot.rotation.x += (targetRotX - pivot.rotation.x) * 0.1;
    camera.position.z += (targetZ - camera.position.z) * 0.1;
    renderer.render(scene, camera);
  };
  animate();

  return {
    resetView: () => {
      targetRotY = -0.42;
      targetRotX = 0.1;
      targetZ = 4.4;
      autoRotate = true;
    },
    toggleAutoRotate: () => {
      autoRotate = !autoRotate;
      return autoRotate;
    },
    dispose: () => {
      cancelAnimationFrame(rafId);
      window.removeEventListener('resize', onResize);
      dom.removeEventListener('pointerdown', onPointerDown);
      dom.removeEventListener('pointermove', onPointerMove);
      dom.removeEventListener('pointerup', onPointerUp);
      dom.removeEventListener('wheel', onWheel);
      dracoLoader.dispose();
      pmrem.dispose();
      envTex.dispose();
      renderer.dispose();
    },
  };
}
