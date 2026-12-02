import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  AnimationController,
  type AnimationControllerSnapshot,
} from '../engine/AnimationController';
import {
  createEmptyDiagnostics,
  loadGLBFromFile,
  loadGLBFromUrl,
  type GLBDiagnostics,
  type LoadedGLBAsset,
} from '../engine/GLBLoader';
import { ObjectInteractionManager } from '../engine/ObjectInteraction';
import type {
  CameraPreset,
  SceneObjectMetadata,
  TimelineEvent,
  VulnerabilityModuleConfig,
} from '../modules/types';

export function useModuleExplorer(moduleConfig: VulnerabilityModuleConfig) {
  const animControllerRef = useRef<AnimationController | null>(null);
  const interactionRef = useRef<ObjectInteractionManager>(new ObjectInteractionManager());

  if (!animControllerRef.current) {
    animControllerRef.current = new AnimationController();
  }

  const [loadedAsset, setLoadedAsset] = useState<LoadedGLBAsset | null>(null);
  const [loadProgress, setLoadProgress] = useState<{ loaded: number; total: number | null } | null>(null);
  const [diagnostics, setDiagnostics] = useState<GLBDiagnostics>(() =>
    createEmptyDiagnostics(moduleConfig.defaultGlbPath)
  );
  const [clipMapping, setClipMapping] = useState<Record<string, string | null>>(() => {
    const initial: Record<string, string | null> = {};
    moduleConfig.actions.forEach((a) => {
      initial[a.id] = null;
    });
    return initial;
  });

  const [playback, setPlayback] = useState<AnimationControllerSnapshot>(() =>
    animControllerRef.current!.getSnapshot()
  );

  const [selectedObject, setSelectedObject] = useState<SceneObjectMetadata | null>(null);
  const [hoveredObject, setHoveredObject] = useState<SceneObjectMetadata | null>(null);
  const [activePreset, setActivePreset] = useState<CameraPreset>(moduleConfig.cameraPresets[0]);
  const [focusObjectTarget, setFocusObjectTarget] = useState<SceneObjectMetadata | null>(null);
  const [completedActionIds, setCompletedActionIds] = useState<string[]>([]);
  const [visitedSectionIds, setVisitedSectionIds] = useState<string[]>([
    moduleConfig.educationalSections[0]?.id ?? '',
  ]);
  const [quizCorrectCount, setQuizCorrectCount] = useState<number>(0);
  const [codeStepOverrideHighlights, setCodeStepOverrideHighlights] = useState<string[] | null>(null);

  // Sync controller callbacks
  useEffect(() => {
    const ctrl = animControllerRef.current!;
    ctrl.setCallbacks({
      onTimeUpdate: (snap) => setPlayback(snap),
      onStateChange: (snap) => setPlayback(snap),
      onClipFinished: (_clipName, actionId) => {
        if (actionId) {
          setCompletedActionIds((prev) => (prev.includes(actionId) ? prev : [...prev, actionId]));
        }
      },
    });
  }, []);

  // Re-apply mapping to controller whenever it changes
  useEffect(() => {
    animControllerRef.current?.setActionClipMapping(clipMapping);
  }, [clipMapping]);

  const applyLoadedAsset = useCallback(
    (asset: LoadedGLBAsset) => {
      setLoadedAsset(asset);
      setDiagnostics(asset.diagnostics);
      setClipMapping(asset.initialClipMapping);
      setSelectedObject(null);
      setFocusObjectTarget(null);

      const ctrl = animControllerRef.current!;
      ctrl.initialize(asset.scene, asset.animations);
      ctrl.setActionClipMapping(asset.initialClipMapping);

      interactionRef.current.registerScene(asset.scene, moduleConfig.expectedObjects);
    },
    [moduleConfig.expectedObjects]
  );

  const activeAbortRef = useRef<AbortController | null>(null);

  const loadFromPublicPath = useCallback(
    async (pathOverride?: string, signalOverride?: AbortSignal) => {
      let signal = signalOverride;
      if (!signal) {
        activeAbortRef.current?.abort();
        const ctrl = new AbortController();
        activeAbortRef.current = ctrl;
        signal = ctrl.signal;
      }
      const targetPath = pathOverride ?? moduleConfig.defaultGlbPath;
      setLoadProgress({ loaded: 0, total: null });
      setDiagnostics((prev) => ({
        ...prev,
        filename: targetPath.split('/').pop() || targetPath,
        source: 'public-path',
        status: 'loading',
        errorMessage: null,
      }));
      try {
        const asset = await loadGLBFromUrl(
          targetPath,
          moduleConfig.expectedObjects,
          moduleConfig.actions,
          {
            signal,
            onProgress: (loaded, total) => {
              if (!signal?.aborted) {
                setLoadProgress({ loaded, total });
              }
            },
          }
        );
        if (signal?.aborted) return;
        setLoadProgress(null);
        applyLoadedAsset(asset);
      } catch (err) {
        if (signal?.aborted || (err instanceof DOMException && err.name === 'AbortError')) {
          return;
        }
        setLoadProgress(null);
        const message = err instanceof Error ? err.message : String(err);
        setDiagnostics((prev) => ({
          ...prev,
          status: 'error',
          errorMessage: message,
        }));
      }
    },
    [applyLoadedAsset, moduleConfig.actions, moduleConfig.defaultGlbPath, moduleConfig.expectedObjects]
  );

  const loadFromFile = useCallback(
    async (file: File) => {
      setDiagnostics((prev) => ({
        ...prev,
        filename: file.name,
        source: 'file-upload',
        status: 'loading',
        errorMessage: null,
      }));
      try {
        const asset = await loadGLBFromFile(
          file,
          moduleConfig.expectedObjects,
          moduleConfig.actions
        );
        applyLoadedAsset(asset);
      } catch (err) {
        const message = err instanceof Error ? err.message : String(err);
        setDiagnostics((prev) => ({
          ...prev,
          status: 'error',
          errorMessage: message,
        }));
      }
    },
    [applyLoadedAsset, moduleConfig.actions, moduleConfig.expectedObjects]
  );

  // Reset explorer state and load default GLB whenever active module changes
  useEffect(() => {
    activeAbortRef.current?.abort();
    const abortCtrl = new AbortController();
    activeAbortRef.current = abortCtrl;

    setLoadedAsset(null);
    setSelectedObject(null);
    setFocusObjectTarget(null);
    setCodeStepOverrideHighlights(null);
    setActivePreset(moduleConfig.cameraPresets[0]);
    setCompletedActionIds([]);
    setVisitedSectionIds([moduleConfig.educationalSections[0]?.id ?? '']);
    setQuizCorrectCount(0);
    animControllerRef.current?.dispose();
    void loadFromPublicPath(undefined, abortCtrl.signal);
    return () => {
      abortCtrl.abort();
      animControllerRef.current?.dispose();
    };
  }, [moduleConfig.id, moduleConfig.cameraPresets, moduleConfig.educationalSections, loadFromPublicPath]);

  // Determine active synchronized timeline event from current action & playback time
  const activeTimelineEvent: TimelineEvent | null = useMemo(() => {
    if (!playback.activeActionId) return null;
    const events = moduleConfig.timelineEvents.filter(
      (ev) => ev.actionId === playback.activeActionId
    );
    if (events.length === 0) return null;
    const match = events.find(
      (ev) =>
        playback.currentTime >= ev.timestampSec && playback.currentTime < ev.endTimestampSec
    );
    return match ?? events[events.length - 1];
  }, [moduleConfig.timelineEvents, playback.activeActionId, playback.currentTime]);

  // Synchronize 3D object highlights from user click, code-step override, OR timeline event
  useEffect(() => {
    if (!loadedAsset) return;
    const getHighlightHex = (actionId: string | null): number => {
      if (!actionId) return 0x56b4e9;
      if (['show-impact', 'show-db-dump', 'error-exposure'].includes(actionId)) return 0xff6b6b;
      if (['launch-attack', 'launch-sqli', 'simulate-compromise', 'show-infection', 'default-creds'].includes(actionId)) {
        return 0xff9f43;
      }
      if (['fix-vulnerability', 'fix-parameterized', 'secure-pipeline', 'harden-config'].includes(actionId)) {
        return 0x36b37e;
      }
      return 0x56b4e9;
    };

    if (selectedObject) {
      interactionRef.current.highlightObjects([selectedObject.objectName], 0x3978d5);
    } else if (codeStepOverrideHighlights && codeStepOverrideHighlights.length > 0) {
      interactionRef.current.highlightObjects(
        codeStepOverrideHighlights,
        getHighlightHex(playback.activeActionId)
      );
    } else if (activeTimelineEvent && playback.status !== 'stopped') {
      interactionRef.current.highlightObjects(
        activeTimelineEvent.highlightObjects,
        getHighlightHex(playback.activeActionId)
      );
    } else {
      interactionRef.current.clearHighlights();
    }
  }, [
    loadedAsset,
    selectedObject,
    codeStepOverrideHighlights,
    activeTimelineEvent,
    playback.status,
    playback.activeActionId,
  ]);

  const triggerAction = useCallback(
    (actionId: string) => {
      const spec = moduleConfig.actions.find((a) => a.id === actionId);
      if (spec) {
        setVisitedSectionIds((prev) =>
          prev.includes(spec.sceneSectionId) ? prev : [...prev, spec.sceneSectionId]
        );
      }
      setSelectedObject(null);
      setCodeStepOverrideHighlights(null);
      const started = animControllerRef.current?.playAction(actionId) ?? false;
      if (started) {
        setCompletedActionIds((prev) => (prev.includes(actionId) ? prev : [...prev, actionId]));
      }
      return started;
    },
    [moduleConfig.actions]
  );

  const executeCodeLine = useCallback(
    (actionId: string, seekSec: number, highlightObjects: string[]) => {
      setSelectedObject(null);
      setCodeStepOverrideHighlights(highlightObjects);
      const ctrl = animControllerRef.current;
      if (!ctrl) return;
      const snap = ctrl.getSnapshot();
      if (snap.activeActionId !== actionId) {
        ctrl.playAction(actionId, 0.1);
      }
      ctrl.seek(seekSec);
      ctrl.pause();
      setCompletedActionIds((prev) => (prev.includes(actionId) ? prev : [...prev, actionId]));
    },
    []
  );

  const clearCodeStep = useCallback(() => {
    setCodeStepOverrideHighlights(null);
    animControllerRef.current?.stop();
  }, []);

  const updateClipMapping = useCallback((actionId: string, clipName: string | null) => {
    setClipMapping((prev) => ({
      ...prev,
      [actionId]: clipName,
    }));
  }, []);

  const selectObjectMetadata = useCallback((meta: SceneObjectMetadata | null, focusCamera = true) => {
    setSelectedObject(meta);
    if (meta && focusCamera) {
      setFocusObjectTarget(meta);
    }
  }, []);

  const markSectionVisited = useCallback((sectionId: string) => {
    setVisitedSectionIds((prev) => (prev.includes(sectionId) ? prev : [...prev, sectionId]));
  }, []);

  const progressPercent = useMemo(() => {
    const totalItems =
      moduleConfig.actions.length + moduleConfig.educationalSections.length + moduleConfig.quiz.length;
    const completed =
      completedActionIds.length + visitedSectionIds.length + quizCorrectCount;
    return Math.min(100, Math.round((completed / Math.max(1, totalItems)) * 100));
  }, [
    completedActionIds.length,
    moduleConfig.actions.length,
    moduleConfig.educationalSections.length,
    moduleConfig.quiz.length,
    quizCorrectCount,
    visitedSectionIds.length,
  ]);

  return {
    animController: animControllerRef.current!,
    interactionManager: interactionRef.current,
    loadedAsset,
    loadProgress,
    diagnostics,
    clipMapping,
    playback,
    selectedObject,
    hoveredObject,
    setHoveredObject,
    activePreset,
    setActivePreset,
    focusObjectTarget,
    setFocusObjectTarget,
    activeTimelineEvent,
    completedActionIds,
    visitedSectionIds,
    quizCorrectCount,
    setQuizCorrectCount,
    progressPercent,
    loadFromPublicPath,
    loadFromFile,
    triggerAction,
    executeCodeLine,
    clearCodeStep,
    updateClipMapping,
    selectObjectMetadata,
    markSectionVisited,
  };
}
