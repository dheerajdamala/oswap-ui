import * as THREE from 'three';
import { DRACOLoader } from 'three/examples/jsm/loaders/DRACOLoader.js';
import { GLTFLoader, type GLTF } from 'three/examples/jsm/loaders/GLTFLoader.js';
import type { ModuleActionSpec, SceneObjectMetadata } from '../modules/types';

export type AssetLoadSource = 'public-path' | 'file-upload';

export type AssetLoadStatus = 'idle' | 'loading' | 'loaded' | 'error';

export interface GLBDiagnostics {
  filename: string;
  source: AssetLoadSource;
  status: AssetLoadStatus;
  fileSizeBytes: number | null;
  objectCount: number;
  meshCount: number;
  animationCount: number;
  animationNames: string[];
  animationDurations: Record<string, number>;
  namedObjects: string[];
  matchedExpectedObjects: string[];
  missingExpectedObjects: string[];
  cameraCount: number;
  warnings: string[];
  errorMessage: string | null;
  loadedAt: string | null;
}

export interface LoadedGLBAsset {
  gltf: GLTF;
  scene: THREE.Group;
  animations: THREE.AnimationClip[];
  diagnostics: GLBDiagnostics;
  initialClipMapping: Record<string, string | null>;
}

const dracoLoader = new DRACOLoader();
dracoLoader.setDecoderPath('/draco/');

const loader = new GLTFLoader();
loader.setDRACOLoader(dracoLoader);

function normalizeName(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]/g, '');
}

export function buildAutoClipMapping(
  actions: ModuleActionSpec[],
  availableClipNames: string[]
): Record<string, string | null> {
  const mapping: Record<string, string | null> = {};
  for (const action of actions) {
    if (availableClipNames.includes(action.expectedClipName)) {
      mapping[action.id] = action.expectedClipName;
      continue;
    }
    const targetNorm = normalizeName(action.expectedClipName);
    const fuzzy = availableClipNames.find((clip) => {
      const clipNorm = normalizeName(clip);
      return clipNorm === targetNorm || clipNorm.includes(targetNorm) || targetNorm.includes(clipNorm);
    });
    mapping[action.id] = fuzzy ?? null;
  }
  return mapping;
}

function inspectLoadedGLTF(
  gltf: GLTF,
  filename: string,
  source: AssetLoadSource,
  fileSizeBytes: number | null,
  expectedObjects: SceneObjectMetadata[],
  actions: ModuleActionSpec[]
): LoadedGLBAsset {
  const namedObjectsSet = new Set<string>();
  let objectCount = 0;
  let meshCount = 0;

  gltf.scene.traverse((obj) => {
    objectCount += 1;
    if (obj.name && obj.name.trim().length > 0) {
      namedObjectsSet.add(obj.name.trim());
    }
    if ((obj as THREE.Mesh).isMesh) {
      meshCount += 1;
      obj.castShadow = true;
      obj.receiveShadow = true;
    }
  });

  const namedObjects = Array.from(namedObjectsSet).sort();
  const animations = gltf.animations ?? [];
  const animationNames = animations.map((clip, idx) => clip.name || `Animation_${idx}`);
  const animationDurations: Record<string, number> = {};
  animations.forEach((clip, idx) => {
    const key = clip.name || `Animation_${idx}`;
    animationDurations[key] = Number(clip.duration.toFixed(2));
  });

  const matchedExpectedObjects: string[] = [];
  const missingExpectedObjects: string[] = [];
  for (const spec of expectedObjects) {
    if (namedObjectsSet.has(spec.objectName)) {
      matchedExpectedObjects.push(spec.objectName);
    } else {
      missingExpectedObjects.push(spec.objectName);
    }
  }

  const initialClipMapping = buildAutoClipMapping(actions, animationNames);
  const warnings: string[] = [];

  if (meshCount === 0) {
    warnings.push('No mesh geometry detected in this GLB file.');
  }
  if (animations.length === 0) {
    warnings.push('No animation clips found. Export Blender NLA Tracks to enable interactive playback.');
  }
  if (missingExpectedObjects.length > 0) {
    warnings.push(
      `Missing ${missingExpectedObjects.length} expected object name(s): ${missingExpectedObjects.join(', ')}.`
    );
  }
  const unmappedActions = actions.filter((a) => !initialClipMapping[a.id]).map((a) => a.expectedClipName);
  if (unmappedActions.length > 0 && animations.length > 0) {
    warnings.push(
      `Some actions need manual clip mapping: ${unmappedActions.join(', ')}.`
    );
  }

  return {
    gltf,
    scene: gltf.scene,
    animations,
    initialClipMapping,
    diagnostics: {
      filename,
      source,
      status: 'loaded',
      fileSizeBytes,
      objectCount,
      meshCount,
      animationCount: animations.length,
      animationNames,
      animationDurations,
      namedObjects,
      matchedExpectedObjects,
      missingExpectedObjects,
      cameraCount: gltf.cameras?.length ?? 0,
      warnings,
      errorMessage: null,
      loadedAt: new Date().toLocaleTimeString(),
    },
  };
}

function validateGlbMagicBytes(buffer: ArrayBuffer, filename: string): void {
  const lower = filename.toLowerCase();
  if (lower.endsWith('.glb')) {
    if (buffer.byteLength < 12) {
      throw new Error(`"${filename}" is too small (${buffer.byteLength} bytes) to be a valid GLB binary.`);
    }
    const view = new DataView(buffer);
    const magic = view.getUint32(0, true);
    if (magic !== 0x46546c67) {
      throw new Error(
        `"${filename}" does not start with a valid glTF binary header ("glTF"). Please export as .glb from Blender.`
      );
    }
  }
}

export async function loadGLBFromFile(
  file: File,
  expectedObjects: SceneObjectMetadata[],
  actions: ModuleActionSpec[]
): Promise<LoadedGLBAsset> {
  const lower = file.name.toLowerCase();
  if (!lower.endsWith('.glb') && !lower.endsWith('.gltf')) {
    throw new Error(`Unsupported file type "${file.name}". Please select a Blender-exported .glb or .gltf asset.`);
  }

  const buffer = await file.arrayBuffer();
  validateGlbMagicBytes(buffer, file.name);

  return new Promise((resolve, reject) => {
    loader.parse(
      buffer,
      '',
      (gltf) => {
        resolve(inspectLoadedGLTF(gltf, file.name, 'file-upload', file.size, expectedObjects, actions));
      },
      (err) => {
        const msg = err instanceof Error ? err.message : String(err);
        reject(new Error(`Failed to parse "${file.name}": ${msg}`));
      }
    );
  });
}

export async function loadGLBFromUrl(
  url: string,
  expectedObjects: SceneObjectMetadata[],
  actions: ModuleActionSpec[],
  options?: {
    signal?: AbortSignal;
    onProgress?: (loadedBytes: number, totalBytes: number | null) => void;
  }
): Promise<LoadedGLBAsset> {
  const response = await fetch(url, {
    cache: 'default',
    signal: options?.signal,
  });
  const filename = url.split('/').pop() || url;

  if (!response.ok) {
    throw new Error(
      `Asset not found at "${url}" (HTTP ${response.status}). Place your exported GLB in public/models/ or upload it manually.`
    );
  }

  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('text/html')) {
    throw new Error(
      `No GLB file found at "${url}" (server returned HTML fallback). Export your Blender scene to public/models/${filename} or use the File Uploader.`
    );
  }

  const totalHeader = response.headers.get('content-length');
  const totalBytes = totalHeader ? Number(totalHeader) || null : null;

  let buffer: ArrayBuffer;
  if (response.body && options?.onProgress) {
    const reader = response.body.getReader();
    const chunks: Uint8Array[] = [];
    let received = 0;
    options.onProgress(0, totalBytes);
    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      if (value) {
        chunks.push(value);
        received += value.byteLength;
        options.onProgress(received, totalBytes);
      }
    }
    const merged = new Uint8Array(received);
    let offset = 0;
    for (const chunk of chunks) {
      merged.set(chunk, offset);
      offset += chunk.byteLength;
    }
    buffer = merged.buffer;
  } else {
    buffer = await response.arrayBuffer();
  }

  validateGlbMagicBytes(buffer, filename);

  return new Promise((resolve, reject) => {
    loader.parse(
      buffer,
      '',
      (gltf) => {
        resolve(inspectLoadedGLTF(gltf, filename, 'public-path', buffer.byteLength, expectedObjects, actions));
      },
      (err) => {
        const msg = err instanceof Error ? err.message : String(err);
        reject(new Error(`Failed to parse GLB at "${url}": ${msg}`));
      }
    );
  });
}

export function createEmptyDiagnostics(expectedPath: string): GLBDiagnostics {
  return {
    filename: expectedPath.split('/').pop() || expectedPath,
    source: 'public-path',
    status: 'idle',
    fileSizeBytes: null,
    objectCount: 0,
    meshCount: 0,
    animationCount: 0,
    animationNames: [],
    animationDurations: {},
    namedObjects: [],
    matchedExpectedObjects: [],
    missingExpectedObjects: [],
    cameraCount: 0,
    warnings: [],
    errorMessage: null,
    loadedAt: null,
  };
}
