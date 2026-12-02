import { Html } from '@react-three/drei';
import type { ObjectInteractionManager } from '../../engine/ObjectInteraction';
import type { ActionTone, InSceneHotspotSpec } from '../../modules/types';

export interface InSceneHotspotsProps {
  hotspots: InSceneHotspotSpec[];
  interactionManager: ObjectInteractionManager;
  activeActionId: string | null;
  onTriggerAction: (actionId: string) => void;
  onStepCode: () => void;
}

const PILL_TONES: Record<ActionTone, string> = {
  cyan: 'border-[#56B4E9] bg-[#FFFDF7]/95 text-[#1D5F96] hover:bg-[#56B4E9]/20',
  amber: 'border-[#FF9F43] bg-[#FFFDF7]/95 text-[#B55B08] hover:bg-[#FFD166]/30',
  red: 'border-[#FF6B6B] bg-[#FFFDF7]/95 text-[#B42323] hover:bg-[#FF6B6B]/20',
  emerald: 'border-[#36B37E] bg-[#FFFDF7]/95 text-[#186A48] hover:bg-[#68D391]/25',
  blue: 'border-[#9277D8] bg-[#FFFDF7]/95 text-[#523996] hover:bg-[#B8A1E3]/25',
};

/**
 * Friendly, colourful interactive pill buttons anchored directly inside the 3D scene.
 */
export function InSceneHotspots({
  hotspots,
  interactionManager,
  activeActionId,
  onTriggerAction,
  onStepCode,
}: InSceneHotspotsProps) {
  return (
    <group>
      {hotspots.map((hs) => {
        const center = interactionManager.getObjectCenter(hs.objectName);
        if (!center) return null;

        const pos: [number, number, number] = [
          center.x + hs.offset[0],
          center.y + hs.offset[1] + 0.55,
          center.z + hs.offset[2],
        ];
        const isActive = hs.actionId !== undefined && hs.actionId === activeActionId;

        return (
          <Html key={hs.id} position={pos} center zIndexRange={[10, 0]}>
            <button
              type="button"
              onClick={(e) => {
                e.stopPropagation();
                if (hs.stepCode) {
                  onStepCode();
                } else if (hs.actionId) {
                  onTriggerAction(hs.actionId);
                }
              }}
              className={`whitespace-nowrap rounded-full border-2 px-3 py-1 text-xs font-semibold shadow-md backdrop-blur-sm transition ${
                PILL_TONES[hs.tone]
              } ${isActive ? 'scale-105 ring-2 ring-[#3978D5]/50' : ''}`}
            >
              {hs.label}
            </button>
          </Html>
        );
      })}
    </group>
  );
}
