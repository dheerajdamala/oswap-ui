import { X } from 'lucide-react';
import type { SceneObjectMetadata } from '../../modules/types';

export interface ObjectInspectorProps {
  selectedObject: SceneObjectMetadata | null;
  allExpectedObjects: SceneObjectMetadata[];
  missingObjectNames: string[];
  isAssetLoaded: boolean;
  onSelectObject: (meta: SceneObjectMetadata) => void;
  onClose: () => void;
}

export function ObjectInspector({
  selectedObject,
  allExpectedObjects,
  missingObjectNames,
  isAssetLoaded,
  onSelectObject,
  onClose,
}: ObjectInspectorProps) {
  return (
    <div className="space-y-3">
      {selectedObject ? (
        <div className="rounded-2xl border border-[#56B4E9]/50 bg-white p-4 shadow-sm">
          <div className="flex items-start justify-between gap-2">
            <div>
              <span className="rounded-full bg-[#56B4E9]/15 px-2 py-0.5 font-mono text-[10px] font-semibold text-[#1D5F96]">
                {selectedObject.objectName}
              </span>
              <h4 className="mt-1 text-sm font-bold text-slate-800">
                {selectedObject.displayName}
              </h4>
              <p className="text-xs font-medium text-[#3978D5]">{selectedObject.role}</p>
            </div>
            <button
              type="button"
              onClick={onClose}
              aria-label="Close object inspector"
              className="rounded-lg p-1 text-slate-400 hover:bg-[#F4F8FF] hover:text-slate-700"
            >
              <X className="h-4 w-4" />
            </button>
          </div>
          <p className="mt-2.5 text-xs leading-relaxed text-slate-600">
            {selectedObject.relevance}
          </p>
        </div>
      ) : (
        <p className="text-xs text-slate-600">
          Click any character, server, shield, or container in the 3D scene—or pick one below—to focus on it.
        </p>
      )}

      <div className="grid grid-cols-2 gap-1.5">
        {allExpectedObjects.map((obj) => {
          const isSelected = selectedObject?.objectName === obj.objectName;
          const isMissing = isAssetLoaded && missingObjectNames.includes(obj.objectName);
          return (
            <button
              key={obj.objectName}
              type="button"
              disabled={isMissing}
              onClick={() => onSelectObject(obj)}
              className={`truncate rounded-xl border px-2.5 py-2 text-left text-xs font-medium transition ${
                isSelected
                  ? 'border-[#3978D5] bg-[#56B4E9]/20 text-[#195385] font-semibold'
                  : isMissing
                    ? 'cursor-not-allowed border-[#FF6B6B]/40 text-rose-400 line-through'
                    : 'border-[#dbe7f7] bg-white text-slate-700 hover:border-[#56B4E9]'
              }`}
            >
              {obj.displayName}
            </button>
          );
        })}
      </div>
    </div>
  );
}
