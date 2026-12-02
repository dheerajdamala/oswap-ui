import * as THREE from 'three';
import type { SceneObjectMetadata } from '../modules/types';

interface MaterialSnapshot {
  mesh: THREE.Mesh;
  originalMaterial: THREE.Material | THREE.Material[];
}

/**
 * Resolves raycasted meshes to canonical Blender object names and manages
 * non-destructive emissive selection & timeline highlighting.
 */
export class ObjectInteractionManager {
  private root: THREE.Object3D | null = null;
  private metadataByName = new Map<string, SceneObjectMetadata>();
  private objectsByName = new Map<string, THREE.Object3D>();
  private highlightedSnapshots: MaterialSnapshot[] = [];

  public registerScene(root: THREE.Object3D, expectedObjects: SceneObjectMetadata[]): {
    found: string[];
    missing: string[];
  } {
    this.clearHighlights();
    this.root = root;
    this.metadataByName.clear();
    this.objectsByName.clear();

    for (const spec of expectedObjects) {
      this.metadataByName.set(spec.objectName, spec);
    }

    root.traverse((obj) => {
      if (obj.name && this.metadataByName.has(obj.name)) {
        this.objectsByName.set(obj.name, obj);
      }
    });

    const found: string[] = [];
    const missing: string[] = [];
    for (const spec of expectedObjects) {
      if (this.objectsByName.has(spec.objectName)) {
        found.push(spec.objectName);
      } else {
        missing.push(spec.objectName);
      }
    }
    return { found, missing };
  }

  /**
   * Walks up the scene graph from a raycasted child mesh to find the canonical interactive object.
   */
  public resolveInteractiveTarget(hitObject: THREE.Object3D | null): SceneObjectMetadata | null {
    let cursor: THREE.Object3D | null = hitObject;
    while (cursor && cursor !== this.root) {
      if (cursor.name && this.metadataByName.has(cursor.name)) {
        return this.metadataByName.get(cursor.name) ?? null;
      }
      cursor = cursor.parent;
    }
    return null;
  }

  public getObjectCenter(objectName: string): THREE.Vector3 | null {
    const target = this.objectsByName.get(objectName);
    if (!target) return null;
    const box = new THREE.Box3().setFromObject(target);
    if (box.isEmpty()) {
      const worldPos = new THREE.Vector3();
      target.getWorldPosition(worldPos);
      return worldPos;
    }
    const center = new THREE.Vector3();
    box.getCenter(center);
    return center;
  }

  public highlightObjects(objectNames: string[], accentHex = 0x22d3ee): void {
    this.clearHighlights();
    const uniqueNames = Array.from(new Set(objectNames));

    for (const name of uniqueNames) {
      const target = this.objectsByName.get(name);
      if (!target) continue;

      target.traverse((child) => {
        const mesh = child as THREE.Mesh;
        if (!mesh.isMesh || !mesh.material) return;

        this.highlightedSnapshots.push({
          mesh,
          originalMaterial: mesh.material,
        });

        const tintMaterial = (mat: THREE.Material): THREE.Material => {
          const cloned = mat.clone();
          if ('emissive' in cloned && cloned instanceof THREE.MeshStandardMaterial) {
            cloned.emissive = new THREE.Color(accentHex);
            cloned.emissiveIntensity = Math.max(cloned.emissiveIntensity, 0.75);
          }
          return cloned;
        };

        if (Array.isArray(mesh.material)) {
          mesh.material = mesh.material.map(tintMaterial);
        } else {
          mesh.material = tintMaterial(mesh.material);
        }
      });
    }
  }

  public clearHighlights(): void {
    for (const snap of this.highlightedSnapshots) {
      const current = snap.mesh.material;
      if (Array.isArray(current)) {
        current.forEach((m) => m.dispose());
      } else if (current) {
        current.dispose();
      }
      snap.mesh.material = snap.originalMaterial;
    }
    this.highlightedSnapshots = [];
  }
}
