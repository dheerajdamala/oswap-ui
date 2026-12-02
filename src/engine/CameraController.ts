import gsap from 'gsap';
import * as THREE from 'three';
import type { OrbitControls as OrbitControlsImpl } from 'three-stdlib';
import type { CameraPreset } from '../modules/types';

/**
 * Smooth GSAP-driven camera & OrbitControls transition manager.
 */
export class CameraController {
  private activeTween: gsap.core.Tween | null = null;
  private activeTargetTween: gsap.core.Tween | null = null;

  public focusPreset(
    camera: THREE.Camera,
    controls: OrbitControlsImpl | null,
    preset: CameraPreset,
    duration = 0.95
  ): void {
    this.animateTo(camera, controls, preset.position, preset.target, duration);
  }

  public focusPoint(
    camera: THREE.Camera,
    controls: OrbitControlsImpl | null,
    point: THREE.Vector3,
    offset: [number, number, number] = [0, 4.2, 6.2],
    duration = 0.85
  ): void {
    const pos: [number, number, number] = [
      point.x + offset[0],
      point.y + offset[1],
      point.z + offset[2],
    ];
    this.animateTo(camera, controls, pos, [point.x, point.y, point.z], duration);
  }

  public animateTo(
    camera: THREE.Camera,
    controls: OrbitControlsImpl | null,
    position: [number, number, number],
    target: [number, number, number],
    duration = 0.9
  ): void {
    this.cancel();

    this.activeTween = gsap.to(camera.position, {
      x: position[0],
      y: position[1],
      z: position[2],
      duration,
      ease: 'power3.out',
      onUpdate: () => {
        camera.updateMatrixWorld();
      },
    });

    if (controls) {
      this.activeTargetTween = gsap.to(controls.target, {
        x: target[0],
        y: target[1],
        z: target[2],
        duration,
        ease: 'power3.out',
        onUpdate: () => {
          controls.update();
        },
      });
    }
  }

  public cancel(): void {
    this.activeTween?.kill();
    this.activeTargetTween?.kill();
    this.activeTween = null;
    this.activeTargetTween = null;
  }
}
