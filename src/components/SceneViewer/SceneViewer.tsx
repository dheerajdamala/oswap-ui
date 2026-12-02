import { Grid, OrbitControls } from '@react-three/drei';
import { Canvas, type ThreeEvent, useFrame, useThree } from '@react-three/fiber';
import { useEffect, useRef, useState } from 'react';
import * as THREE from 'three';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import type { AnimationController } from '../../engine/AnimationController';
import { CameraController } from '../../engine/CameraController';
import type { GLBDiagnostics, LoadedGLBAsset } from '../../engine/GLBLoader';
import type { ObjectInteractionManager } from '../../engine/ObjectInteraction';
import type { CameraPreset, InSceneHotspotSpec, SceneObjectMetadata } from '../../modules/types';
import { InSceneHotspots } from './InSceneHotspots';
import { LivelyEffects } from './LivelyEffects';

interface SceneContentProps {
  loadedAsset: LoadedGLBAsset | null;
  animController: AnimationController;
  interactionManager: ObjectInteractionManager;
  activePreset: CameraPreset;
  focusObjectTarget: SceneObjectMetadata | null;
  hotspots: InSceneHotspotSpec[];
  showHotspots: boolean;
  twilightMode: boolean;
  activeActionId: string | null;
  onTriggerAction: (actionId: string) => void;
  onStepCode: () => void;
  onSelectObject: (meta: SceneObjectMetadata | null) => void;
  onHoverObject: (meta: SceneObjectMetadata | null) => void;
}

function SceneContent({
  loadedAsset,
  animController,
  interactionManager,
  activePreset,
  focusObjectTarget,
  hotspots,
  showHotspots,
  twilightMode,
  activeActionId,
  onTriggerAction,
  onStepCode,
  onSelectObject,
  onHoverObject,
}: SceneContentProps) {
  const { camera, gl } = useThree();
  const controlsRef = useRef<OrbitControlsImpl | null>(null);
  const cameraControllerRef = useRef<CameraController>(new CameraController());

  useFrame((_state, delta) => {
    animController.update(Math.min(delta, 0.1));
  });

  useEffect(() => {
    cameraControllerRef.current.focusPreset(camera, controlsRef.current, activePreset);
  }, [activePreset, camera]);

  useEffect(() => {
    if (!focusObjectTarget) return;
    const center = interactionManager.getObjectCenter(focusObjectTarget.objectName);
    if (center) {
      cameraControllerRef.current.focusPoint(
        camera,
        controlsRef.current,
        center,
        focusObjectTarget.cameraOffset ?? [0, 3.8, 5.4]
      );
    }
  }, [focusObjectTarget, camera, interactionManager]);

  const handlePointerClick = (event: ThreeEvent<MouseEvent>) => {
    event.stopPropagation();
    const meta = interactionManager.resolveInteractiveTarget(event.object);
    if (meta) {
      onSelectObject(meta);
    }
  };

  const handlePointerMove = (event: ThreeEvent<PointerEvent>) => {
    event.stopPropagation();
    const meta = interactionManager.resolveInteractiveTarget(event.object);
    onHoverObject(meta);
    gl.domElement.style.cursor = meta ? 'pointer' : 'grab';
  };

  const handlePointerOut = () => {
    onHoverObject(null);
    gl.domElement.style.cursor = 'grab';
  };

  return (
    <>
      {/* Studio Diorama Sky & Contrast Lighting (Day / Twilight Streetlight Mode) */}
      <color attach="background" args={[twilightMode ? '#1A2642' : '#DCE9FA']} />
      <fog attach="fog" args={[twilightMode ? '#1A2642' : '#DCE9FA', 34, 72]} />

      <hemisphereLight
        args={[twilightMode ? '#6085c9' : '#ffffff', twilightMode ? '#222b42' : '#8fa3bf', twilightMode ? 0.24 : 0.50]}
      />
      <ambientLight intensity={twilightMode ? 0.12 : 0.18} color={twilightMode ? '#93c5fd' : '#fffcf5'} />
      <directionalLight
        position={[-9, 15, 12]}
        intensity={twilightMode ? 0.52 : 1.50}
        color={twilightMode ? '#a5c4ff' : '#fff8ea'}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-bias={-0.0004}
        shadow-camera-near={1}
        shadow-camera-far={45}
        shadow-camera-left={-14}
        shadow-camera-right={14}
        shadow-camera-top={14}
        shadow-camera-bottom={-14}
      />
      <directionalLight
        position={[11, 8, -11]}
        intensity={twilightMode ? 0.42 : 0.48}
        color={twilightMode ? '#38bdf8' : '#7dd3fc'}
      />

      <OrbitControls
        ref={controlsRef}
        makeDefault
        enableDamping
        dampingFactor={0.08}
        minDistance={4}
        maxDistance={36}
        maxPolarAngle={Math.PI * 0.48}
        onStart={() => cameraControllerRef.current.cancel()}
      />

      {loadedAsset ? (
        <group>
          <primitive
            object={loadedAsset.scene}
            onClick={handlePointerClick}
            onPointerMove={handlePointerMove}
            onPointerOut={handlePointerOut}
          />
          <LivelyEffects sceneRoot={loadedAsset.scene} twilightMode={twilightMode} />
          {showHotspots && hotspots.length > 0 && (
            <InSceneHotspots
              hotspots={hotspots}
              interactionManager={interactionManager}
              activeActionId={activeActionId}
              onTriggerAction={onTriggerAction}
              onStepCode={onStepCode}
            />
          )}
        </group>
      ) : (
        <Grid
          position={[0, 0, 0]}
          args={[26, 26]}
          cellSize={1}
          cellThickness={0.5}
          cellColor="#bfdbfe"
          sectionSize={4}
          sectionThickness={0.9}
          sectionColor="#93c5fd"
          fadeDistance={28}
          infiniteGrid
        />
      )}
    </>
  );
}

export interface SceneViewerProps {
  loadedAsset: LoadedGLBAsset | null;
  loadProgress?: { loaded: number; total: number | null } | null;
  diagnostics: GLBDiagnostics;
  animController: AnimationController;
  interactionManager: ObjectInteractionManager;
  activePreset: CameraPreset;
  cameraPresets: CameraPreset[];
  hotspots?: InSceneHotspotSpec[];
  activeActionId: string | null;
  onTriggerAction: (actionId: string) => void;
  onStepCode: () => void;
  onSelectPreset: (preset: CameraPreset) => void;
  focusObjectTarget: SceneObjectMetadata | null;
  hoveredObject: SceneObjectMetadata | null;
  onSelectObject: (meta: SceneObjectMetadata | null) => void;
  onHoverObject: (meta: SceneObjectMetadata | null) => void;
  onOpenUploader: () => void;
  onReloadPublic: () => void;
}

export function SceneViewer({
  loadedAsset,
  loadProgress = null,
  diagnostics,
  animController,
  interactionManager,
  activePreset,
  cameraPresets,
  hotspots = [],
  activeActionId,
  onTriggerAction,
  onStepCode,
  onSelectPreset,
  focusObjectTarget,
  hoveredObject,
  onSelectObject,
  onHoverObject,
  onOpenUploader,
  onReloadPublic,
}: SceneViewerProps) {
  const [showHotspots, setShowHotspots] = useState(true);
  const [twilightMode, setTwilightMode] = useState(false);

  return (
    <div
      className={`relative h-full min-h-[340px] w-full overflow-hidden rounded-2xl border shadow-sm transition-colors ${
        twilightMode ? 'border-[#2d3e66] bg-[#1A2642]' : 'border-[#dbe7f7] bg-[#EEF5FF]'
      }`}
    >
      <Canvas
        shadows
        dpr={[1, 2]}
        camera={{ position: [0, 10.8, 17.8], fov: 42, near: 0.1, far: 120 }}
        onPointerMissed={() => onSelectObject(null)}
        gl={{ antialias: true, toneMapping: THREE.ACESFilmicToneMapping, toneMappingExposure: twilightMode ? 1.05 : 0.92 }}
      >
        <SceneContent
          loadedAsset={loadedAsset}
          animController={animController}
          interactionManager={interactionManager}
          activePreset={activePreset}
          focusObjectTarget={focusObjectTarget}
          hotspots={hotspots}
          showHotspots={showHotspots}
          twilightMode={twilightMode}
          activeActionId={activeActionId}
          onTriggerAction={onTriggerAction}
          onStepCode={onStepCode}
          onSelectObject={onSelectObject}
          onHoverObject={onHoverObject}
        />
      </Canvas>

      {/* Camera Presets, Twilight Lights & 3D Buttons Toggle */}
      <div className="pointer-events-auto absolute left-3 top-3 flex flex-wrap items-center gap-1.5">
        {cameraPresets.map((preset) => {
          const isActive = preset.id === activePreset.id;
          return (
            <button
              key={preset.id}
              type="button"
              onClick={() => onSelectPreset(preset)}
              className={`rounded-xl px-3 py-1.5 text-xs font-semibold shadow-sm transition ${
                isActive
                  ? 'bg-[#3978D5] text-white'
                  : 'border border-[#dbe7f7] bg-[#FFFDF7]/95 text-slate-700 hover:border-[#56B4E9] hover:text-[#3978D5]'
              }`}
            >
              {preset.label}
            </button>
          );
        })}
        <button
          type="button"
          onClick={() => setTwilightMode((v) => !v)}
          className={`rounded-xl border px-3 py-1.5 text-xs font-semibold shadow-sm transition ${
            twilightMode
              ? 'border-amber-400/70 bg-amber-400/20 text-amber-200'
              : 'border-[#dbe7f7] bg-[#FFFDF7]/95 text-amber-700 hover:border-amber-400'
          }`}
        >
          {twilightMode ? 'Twilight Glow: On' : 'Daylight / Streetlights'}
        </button>
        {hotspots.length > 0 && (
          <button
            type="button"
            onClick={() => setShowHotspots((v) => !v)}
            className={`rounded-xl border px-3 py-1.5 text-xs font-semibold shadow-sm transition ${
              showHotspots
                ? 'border-[#9277D8]/50 bg-[#FFFDF7]/95 text-[#6446B4]'
                : 'border-[#dbe7f7] bg-[#FFFDF7]/80 text-slate-400'
            }`}
          >
            3D Buttons: {showHotspots ? 'On' : 'Off'}
          </button>
        )}
      </div>

      {/* Hover Pill */}
      {hoveredObject && (
        <div className="pointer-events-none absolute right-3 top-3 rounded-xl border border-[#56B4E9]/50 bg-[#FFFDF7]/95 px-3 py-1.5 text-xs shadow-md">
          <span className="font-semibold text-[#3978D5]">{hoveredObject.displayName}</span>
          <span className="mx-1.5 text-slate-400">·</span>
          <span className="text-slate-600">{hoveredObject.role}</span>
        </div>
      )}

      {/* Awaiting GLB Overlay */}
      {!loadedAsset && (
        <div className="absolute inset-0 flex items-center justify-center bg-[#F4F8FF]/85 p-6 backdrop-blur-sm">
          <div className="w-full max-w-md rounded-2xl border border-[#dbe7f7] bg-[#FFFDF7] p-6 text-center shadow-lg">
            <h3 className="text-base font-bold text-slate-800">
              {diagnostics.status === 'loading' ? 'Loading 3D Scene...' : 'Load 3D Scene (.glb)'}
            </h3>
            {diagnostics.status === 'loading' ? (
              <div className="mt-3 space-y-2">
                <div className="h-2 w-full overflow-hidden rounded-full bg-blue-100">
                  <div
                    className="h-full rounded-full bg-[#3978D5] transition-all duration-150"
                    style={{
                      width:
                        loadProgress && loadProgress.total
                          ? `${Math.min(100, Math.round((loadProgress.loaded / loadProgress.total) * 100))}%`
                          : '45%',
                    }}
                  />
                </div>
                <p className="text-xs font-medium text-slate-500">
                  {loadProgress && loadProgress.total
                    ? `${Math.min(100, Math.round((loadProgress.loaded / loadProgress.total) * 100))}% · ${Math.round(loadProgress.loaded / 1024)} KB / ${Math.round(loadProgress.total / 1024)} KB`
                    : `${diagnostics.filename}...`}
                </p>
              </div>
            ) : (
              <>
                <p className="mt-1.5 text-sm text-slate-600">
                  Upload a <code className="font-mono text-[#3978D5]">.glb</code> file or load from{' '}
                  <code className="font-mono text-[#3978D5]">public/models/</code>.
                </p>
                {diagnostics.errorMessage && (
                  <div className="mt-3 rounded-xl border border-[#FFD166] bg-[#FFD166]/20 p-2.5 text-left text-xs text-amber-900">
                    {diagnostics.errorMessage}
                  </div>
                )}
                <div className="mt-4 flex justify-center gap-2.5">
                  <button
                    type="button"
                    onClick={onOpenUploader}
                    className="rounded-xl bg-[#3978D5] px-4 py-2 text-xs font-semibold text-white hover:bg-[#2c66be]"
                  >
                    Upload GLB
                  </button>
                  <button
                    type="button"
                    onClick={onReloadPublic}
                    className="rounded-xl border border-[#dbe7f7] bg-[#F4F8FF] px-4 py-2 text-xs font-semibold text-slate-700 hover:bg-blue-50"
                  >
                    Retry public/models/
                  </button>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
