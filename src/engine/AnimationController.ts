import * as THREE from 'three';

export type PlaybackStatus = 'stopped' | 'playing' | 'paused';

export interface AnimationControllerSnapshot {
  status: PlaybackStatus;
  activeClipName: string | null;
  activeActionId: string | null;
  currentTime: number;
  duration: number;
  speed: number;
  loop: boolean;
}

export interface AnimationControllerCallbacks {
  onTimeUpdate?: (snapshot: AnimationControllerSnapshot) => void;
  onClipFinished?: (clipName: string, actionId: string | null) => void;
  onStateChange?: (snapshot: AnimationControllerSnapshot) => void;
}

/**
 * Reusable Three.js AnimationMixer controller supporting single-active-clip
 * enforcement, crossfading, speed, loop mode, scrubbing, and action-to-clip mapping.
 */
export class AnimationController {
  private mixer: THREE.AnimationMixer | null = null;
  private clipsByName = new Map<string, THREE.AnimationClip>();
  private actionsByName = new Map<string, THREE.AnimationAction>();
  private actionToClipMap = new Map<string, string | null>();

  private currentAction: THREE.AnimationAction | null = null;
  private activeClipName: string | null = null;
  private activeActionId: string | null = null;
  private status: PlaybackStatus = 'stopped';
  private speed = 1.0;
  private loop = false;
  private callbacks: AnimationControllerCallbacks;
  private finishedListener:
    | ((event: { action: THREE.AnimationAction; direction: number }) => void)
    | null = null;

  constructor(callbacks: AnimationControllerCallbacks = {}) {
    this.callbacks = callbacks;
  }

  public setCallbacks(callbacks: AnimationControllerCallbacks): void {
    this.callbacks = callbacks;
  }

  public initialize(root: THREE.Object3D, clips: THREE.AnimationClip[]): void {
    this.dispose();
    this.mixer = new THREE.AnimationMixer(root);
    this.clipsByName.clear();
    this.actionsByName.clear();

    for (const clip of clips) {
      if (!clip.name) continue;
      this.clipsByName.set(clip.name, clip);
      const action = this.mixer.clipAction(clip);
      action.clampWhenFinished = true;
      action.setLoop(this.loop ? THREE.LoopRepeat : THREE.LoopOnce, this.loop ? Infinity : 1);
      this.actionsByName.set(clip.name, action);
    }

    this.finishedListener = (event) => {
      if (!this.loop && event.action === this.currentAction) {
        this.status = 'paused';
        const snap = this.getSnapshot();
        this.callbacks.onStateChange?.(snap);
        if (this.activeClipName) {
          this.callbacks.onClipFinished?.(this.activeClipName, this.activeActionId);
        }
      }
    };

    this.mixer.addEventListener('finished', this.finishedListener);
    this.emitState();
  }

  public setActionClipMapping(mapping: Record<string, string | null>): void {
    this.actionToClipMap.clear();
    for (const [actionId, clipName] of Object.entries(mapping)) {
      this.actionToClipMap.set(actionId, clipName);
    }
  }

  public getAvailableClipNames(): string[] {
    return Array.from(this.clipsByName.keys());
  }

  public playAction(actionId: string, crossFadeDuration = 0.28): boolean {
    const clipName = this.actionToClipMap.get(actionId);
    if (!clipName) return false;
    return this.playClip(clipName, actionId, crossFadeDuration);
  }

  public playClip(clipName: string, actionId: string | null = null, crossFadeDuration = 0.28): boolean {
    if (!this.mixer) return false;
    const nextAction = this.actionsByName.get(clipName);
    if (!nextAction) return false;

    const prevAction = this.currentAction;
    this.activeClipName = clipName;
    this.activeActionId = actionId;
    this.status = 'playing';

    nextAction.enabled = true;
    nextAction.paused = false;
    nextAction.setEffectiveTimeScale(this.speed);
    nextAction.setEffectiveWeight(1);
    nextAction.setLoop(this.loop ? THREE.LoopRepeat : THREE.LoopOnce, this.loop ? Infinity : 1);
    nextAction.clampWhenFinished = true;

    // Prevent conflicting simultaneous clips
    for (const [name, action] of this.actionsByName.entries()) {
      if (name !== clipName && action !== prevAction) {
        action.stop();
      }
    }

    nextAction.reset();
    nextAction.play();

    if (prevAction && prevAction !== nextAction && prevAction.isRunning()) {
      prevAction.crossFadeTo(nextAction, crossFadeDuration, false);
    }

    this.currentAction = nextAction;
    this.emitState();
    return true;
  }

  public pause(): void {
    if (!this.currentAction || this.status !== 'playing') return;
    this.currentAction.paused = true;
    this.status = 'paused';
    this.emitState();
  }

  public resume(): void {
    if (!this.currentAction) return;
    const clip = this.currentAction.getClip();
    if (this.currentAction.time >= clip.duration - 0.01 && !this.loop) {
      this.replay();
      return;
    }
    this.currentAction.paused = false;
    this.currentAction.enabled = true;
    this.currentAction.setEffectiveTimeScale(this.speed);
    this.status = 'playing';
    this.emitState();
  }

  public stop(): void {
    if (this.mixer) {
      this.mixer.stopAllAction();
    }
    if (this.currentAction) {
      this.currentAction.time = 0;
    }
    this.status = 'stopped';
    this.emitState();
  }

  public replay(): void {
    if (!this.activeClipName) return;
    this.playClip(this.activeClipName, this.activeActionId, 0.12);
  }

  public seek(timeSec: number): void {
    if (!this.currentAction || !this.mixer) return;
    const clip = this.currentAction.getClip();
    const clamped = Math.max(0, Math.min(timeSec, clip.duration));
    this.currentAction.enabled = true;
    this.currentAction.play();
    this.currentAction.time = clamped;
    const wasPaused = this.status !== 'playing';
    this.currentAction.paused = wasPaused;
    this.mixer.update(0);
    this.callbacks.onTimeUpdate?.(this.getSnapshot());
  }

  public setSpeed(speed: number): void {
    this.speed = Math.max(0.25, Math.min(speed, 3.0));
    if (this.currentAction) {
      this.currentAction.setEffectiveTimeScale(this.speed);
    }
    this.emitState();
  }

  public setLoop(loop: boolean): void {
    this.loop = loop;
    for (const action of this.actionsByName.values()) {
      action.setLoop(loop ? THREE.LoopRepeat : THREE.LoopOnce, loop ? Infinity : 1);
    }
    this.emitState();
  }

  public update(deltaSec: number): void {
    if (!this.mixer || this.status !== 'playing') return;
    this.mixer.update(deltaSec);
    this.callbacks.onTimeUpdate?.(this.getSnapshot());
  }

  public getSnapshot(): AnimationControllerSnapshot {
    const duration = this.currentAction ? this.currentAction.getClip().duration : 0;
    const currentTime = this.currentAction ? this.currentAction.time : 0;
    return {
      status: this.status,
      activeClipName: this.activeClipName,
      activeActionId: this.activeActionId,
      currentTime,
      duration,
      speed: this.speed,
      loop: this.loop,
    };
  }

  private emitState(): void {
    const snap = this.getSnapshot();
    this.callbacks.onStateChange?.(snap);
    this.callbacks.onTimeUpdate?.(snap);
  }

  public dispose(): void {
    if (this.mixer && this.finishedListener) {
      this.mixer.removeEventListener('finished', this.finishedListener);
    }
    this.mixer?.stopAllAction();
    this.mixer = null;
    this.currentAction = null;
    this.activeClipName = null;
    this.activeActionId = null;
    this.status = 'stopped';
  }
}
