import { useFrame } from '@react-three/fiber';
import { useEffect, useMemo, useRef, useState } from 'react';
import * as THREE from 'three';

interface LampNodeInfo {
  id: string;
  position: [number, number, number];
  color: string;
  size: number;
  kind: 'lamp' | 'beacon' | 'bollard';
  phase: number;
}

interface SwayNodeInfo {
  obj: THREE.Object3D;
  baseRotX: number;
  baseRotZ: number;
  phase: number;
}

function createRadialGlowTexture(): THREE.CanvasTexture | null {
  if (typeof document === 'undefined') return null;
  const size = 128;
  const canvas = document.createElement('canvas');
  canvas.width = size;
  canvas.height = size;
  const ctx = canvas.getContext('2d');
  if (!ctx) return null;

  const grad = ctx.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  grad.addColorStop(0.0, 'rgba(255, 255, 255, 1.0)');
  grad.addColorStop(0.22, 'rgba(255, 240, 200, 0.72)');
  grad.addColorStop(0.55, 'rgba(255, 210, 130, 0.24)');
  grad.addColorStop(1.0, 'rgba(255, 190, 90, 0.0)');
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, size, size);

  const tex = new THREE.CanvasTexture(canvas);
  tex.needsUpdate = true;
  return tex;
}

export interface LivelyEffectsProps {
  sceneRoot: THREE.Object3D;
  twilightMode: boolean;
}

export function LivelyEffects({ sceneRoot, twilightMode }: LivelyEffectsProps) {
  const [emitters, setEmitters] = useState<LampNodeInfo[]>([]);
  const swayNodesRef = useRef<SwayNodeInfo[]>([]);
  const spriteRefs = useRef<Array<THREE.Sprite | null>>([]);
  const lightRefs = useRef<Array<THREE.PointLight | null>>([]);
  const pointsRef = useRef<THREE.Points | null>(null);

  const glowTexture = useMemo(() => createRadialGlowTexture(), []);

  // Generate 54 ambient floating glowing motes gently drifting over the diorama plaza
  const { motePositions, moteBasePositions, motePhases } = useMemo(() => {
    const count = 54;
    const pos = new Float32Array(count * 3);
    const base = new Float32Array(count * 3);
    const phases = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      const r = 2.0 + ((i * 73) % 95) * 0.1;
      const theta = ((i * 137.5) % 360) * (Math.PI / 180);
      const x = Math.cos(theta) * r;
      const z = Math.sin(theta) * r;
      const y = 0.6 + ((i * 29) % 45) * 0.1;
      pos[i * 3] = x;
      pos[i * 3 + 1] = y;
      pos[i * 3 + 2] = z;
      base[i * 3] = x;
      base[i * 3 + 1] = y;
      base[i * 3 + 2] = z;
      phases[i] = i * 0.47;
    }
    return { motePositions: pos, moteBasePositions: base, motePhases: phases };
  }, []);

  useEffect(() => {
    sceneRoot.updateMatrixWorld(true);
    const foundEmitters: LampNodeInfo[] = [];
    const foundSway: SwayNodeInfo[] = [];
    const worldVec = new THREE.Vector3();

    sceneRoot.traverse((obj) => {
      const n = obj.name;
      const isLamp = /Live_LampGlow_\d+$|^Lamp_\d+_Bulb$/i.test(n);
      const isBeacon = /^Live_Beacon_\d+$/i.test(n);
      const isBollard = /^Live_BollardGlow_\d+$/i.test(n);
      const isWindow = /^Live_WindowGlow_/i.test(n);

      if (obj instanceof THREE.Mesh) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        for (const m of mats) {
          if (m instanceof THREE.MeshStandardMaterial) {
            if (isLamp) {
              m.emissive.set('#ffb833');
              m.emissiveIntensity = twilightMode ? 3.8 : 2.5;
            } else if (isBeacon) {
              m.emissiveIntensity = twilightMode ? 3.6 : 2.3;
            } else if (isBollard) {
              m.emissive.set('#22d3ee');
              m.emissiveIntensity = twilightMode ? 3.0 : 1.9;
            } else if (isWindow) {
              m.emissive.set('#ffbd4a');
              m.emissiveIntensity = twilightMode ? 2.6 : 1.4;
            }
          }
        }
      }

      if (isLamp || isBeacon || isBollard) {
        obj.getWorldPosition(worldVec);
        let color = '#ffbe47';
        let size = 2.6;
        let kind: LampNodeInfo['kind'] = 'lamp';
        if (isBeacon) {
          kind = 'beacon';
          size = 1.6;
          color = obj instanceof THREE.Mesh && obj.material instanceof THREE.MeshStandardMaterial && obj.material.color.r > 0.6
            ? '#ff4d5a'
            : '#38bdf8';
        } else if (isBollard) {
          kind = 'bollard';
          size = 0.95;
          color = '#22d3ee';
        }
        foundEmitters.push({
          id: n,
          position: [worldVec.x, worldVec.y, worldVec.z],
          color,
          size,
          kind,
          phase: foundEmitters.length * 0.9,
        });
      }

      if (/^Live_TreeCanopy_|^Tree_.*_Leaf_/i.test(n)) {
        foundSway.push({
          obj,
          baseRotX: obj.rotation.x,
          baseRotZ: obj.rotation.z,
          phase: foundSway.length * 0.65,
        });
      }
    });

    swayNodesRef.current = foundSway;
    spriteRefs.current = [];
    lightRefs.current = [];
    setEmitters(foundEmitters);
  }, [sceneRoot, twilightMode]);

  useFrame((state) => {
    const t = state.clock.getElapsedTime();

    // Gently flicker lamp halos and pulse rooftop status beacons
    for (let i = 0; i < emitters.length; i++) {
      const info = emitters[i];
      const sprite = spriteRefs.current[i];
      const light = lightRefs.current[i];
      if (info.kind === 'beacon') {
        const pulse = 0.45 + 0.55 * (0.5 + 0.5 * Math.sin(t * 3.4 + info.phase));
        const s = info.size * (0.75 + 0.45 * pulse);
        if (sprite) {
          sprite.scale.set(s, s, 1);
          sprite.material.opacity = (twilightMode ? 0.92 : 0.62) * pulse;
        }
      } else {
        const shimmer = 0.92 + 0.08 * Math.sin(t * 2.1 + info.phase) + 0.04 * Math.sin(t * 5.3 + info.phase);
        const mult = twilightMode ? 1.25 : 0.92;
        if (sprite) {
          const s = info.size * shimmer * mult;
          sprite.scale.set(s, s, 1);
          sprite.material.opacity = twilightMode ? 0.85 : 0.48;
        }
        if (light) {
          light.intensity = (twilightMode ? 3.8 : 1.75) * shimmer;
        }
      }
    }

    // Gentle plaza breeze sway on leafy tree canopies
    const sways = swayNodesRef.current;
    for (let i = 0; i < sways.length; i++) {
      const sw = sways[i];
      sw.obj.rotation.z = sw.baseRotZ + Math.sin(t * 1.15 + sw.phase) * 0.028;
      sw.obj.rotation.x = sw.baseRotX + Math.cos(t * 0.9 + sw.phase) * 0.018;
    }

    // Subtle rising & drifting glowing light motes over the plaza
    if (pointsRef.current) {
      const attr = pointsRef.current.geometry.getAttribute('position') as THREE.BufferAttribute;
      const arr = attr.array as Float32Array;
      const count = motePhases.length;
      for (let i = 0; i < count; i++) {
        const ph = motePhases[i];
        arr[i * 3] = moteBasePositions[i * 3] + Math.sin(t * 0.45 + ph) * 0.42;
        arr[i * 3 + 1] = moteBasePositions[i * 3 + 1] + ((t * 0.18 + ph) % 2.4) * 0.35;
        arr[i * 3 + 2] = moteBasePositions[i * 3 + 2] + Math.cos(t * 0.4 + ph * 1.3) * 0.42;
      }
      attr.needsUpdate = true;
    }
  });

  // Cap real Three.js PointLights to 6 main streetlamps for high framerate across devices
  let pointLightsRemaining = 6;

  return (
    <group name="__lively_effects">
      {emitters.map((em, idx) => {
        const attachPointLight = em.kind === 'lamp' && pointLightsRemaining > 0;
        if (attachPointLight) pointLightsRemaining--;
        return (
          <group key={em.id} position={em.position}>
            {glowTexture && (
              <sprite
                ref={(el) => {
                  spriteRefs.current[idx] = el;
                }}
                scale={[em.size, em.size, 1]}
              >
                <spriteMaterial
                  map={glowTexture}
                  color={em.color}
                  transparent
                  opacity={twilightMode ? 0.85 : 0.48}
                  depthWrite={false}
                  blending={THREE.AdditiveBlending}
                />
              </sprite>
            )}
            {attachPointLight && (
              <pointLight
                ref={(el) => {
                  lightRefs.current[idx] = el;
                }}
                color={em.color}
                intensity={twilightMode ? 3.8 : 1.75}
                distance={7.5}
                decay={1.8}
              />
            )}
          </group>
        );
      })}

      {/* Ambient Floating Plaza Firefly / Data Motes */}
      <points ref={pointsRef}>
        <bufferGeometry>
          <bufferAttribute
            attach="attributes-position"
            count={motePhases.length}
            array={motePositions}
            itemSize={3}
          />
        </bufferGeometry>
        <pointsMaterial
          color={twilightMode ? '#ffd166' : '#ffe28a'}
          size={twilightMode ? 0.14 : 0.09}
          transparent
          opacity={twilightMode ? 0.85 : 0.55}
          depthWrite={false}
          blending={THREE.AdditiveBlending}
        />
      </points>
    </group>
  );
}
