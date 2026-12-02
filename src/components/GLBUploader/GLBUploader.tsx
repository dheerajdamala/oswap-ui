import { AlertTriangle, CheckCircle2, FileUp, FolderOpen, RefreshCw } from 'lucide-react';
import { useRef, useState, type DragEvent } from 'react';
import type { GLBDiagnostics } from '../../engine/GLBLoader';
import type { ModuleActionSpec } from '../../modules/types';

export interface GLBUploaderProps {
  diagnostics: GLBDiagnostics;
  actions: ModuleActionSpec[];
  clipMapping: Record<string, string | null>;
  defaultGlbPath: string;
  onUploadFile: (file: File) => Promise<void>;
  onLoadPublicPath: () => Promise<void>;
  onUpdateClipMapping: (actionId: string, clipName: string | null) => void;
  fileInputRef?: React.RefObject<HTMLInputElement>;
}

export function GLBUploader({
  diagnostics,
  actions,
  clipMapping,
  defaultGlbPath,
  onUploadFile,
  onLoadPublicPath,
  onUpdateClipMapping,
  fileInputRef,
}: GLBUploaderProps) {
  const localInputRef = useRef<HTMLInputElement>(null);
  const inputRef = fileInputRef ?? localInputRef;
  const [isDragging, setIsDragging] = useState(false);

  const handleFileChange = (files: FileList | null) => {
    const file = files?.[0];
    if (file) void onUploadFile(file);
  };

  const handleDrop = (e: DragEvent<HTMLDivElement>) => {
    e.preventDefault();
    setIsDragging(false);
    handleFileChange(e.dataTransfer.files);
  };

  return (
    <div className="space-y-3">
      <div
        onDragOver={(e) => {
          e.preventDefault();
          setIsDragging(true);
        }}
        onDragLeave={() => setIsDragging(false)}
        onDrop={handleDrop}
        onClick={() => inputRef.current?.click()}
        className={`cursor-pointer rounded-2xl border-2 border-dashed p-4 text-center transition ${
          isDragging ? 'border-[#3978D5] bg-[#56B4E9]/10' : 'border-[#cbdcf4] bg-white hover:border-[#56B4E9]'
        }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept=".glb,.gltf"
          className="hidden"
          onChange={(e) => handleFileChange(e.target.files)}
        />
        <FileUp className="mx-auto h-5 w-5 text-[#3978D5]" />
        <p className="mt-1.5 text-xs font-semibold text-slate-700">
          Drop a Blender .glb here or click to upload
        </p>
      </div>

      <button
        type="button"
        onClick={() => void onLoadPublicPath()}
        className="flex w-full items-center justify-center gap-2 rounded-xl border border-[#dbe7f7] bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:border-[#56B4E9]"
      >
        <FolderOpen className="h-3.5 w-3.5 text-[#3978D5]" />
        Load {defaultGlbPath}
        <RefreshCw className="ml-auto h-3 w-3 text-slate-400" />
      </button>

      {diagnostics.errorMessage && (
        <div className="flex items-start gap-2 rounded-xl border border-[#FF6B6B]/40 bg-[#FFF5F5] p-3 text-xs text-[#9B1C1C]">
          <AlertTriangle className="mt-0.5 h-3.5 w-3.5 shrink-0" />
          <span>{diagnostics.errorMessage}</span>
        </div>
      )}

      {/* Diagnostics */}
      <div className="space-y-2 rounded-2xl border border-[#dbe7f7] bg-white p-3 text-xs">
        <div className="flex items-center justify-between">
          <span className="font-mono font-semibold text-slate-700">{diagnostics.filename}</span>
          <span className="rounded-full bg-[#68D391]/25 px-2 py-0.5 font-mono text-[10px] font-bold uppercase text-[#135A3C]">
            {diagnostics.status}
          </span>
        </div>
        <div className="flex justify-between font-mono text-[11px] text-slate-500">
          <span>
            {diagnostics.objectCount} nodes ({diagnostics.meshCount} meshes)
          </span>
          <span>{diagnostics.animationCount} clips</span>
        </div>
        <div className="flex flex-wrap gap-1 pt-1">
          {diagnostics.matchedExpectedObjects.map((name) => (
            <span
              key={name}
              className="inline-flex items-center gap-1 rounded-full bg-[#68D391]/20 px-2 py-0.5 font-mono text-[10px] font-medium text-[#135A3C]"
            >
              <CheckCircle2 className="h-2.5 w-2.5" />
              {name}
            </span>
          ))}
        </div>
      </div>

      {/* Animation Clip Mapping */}
      <div className="space-y-2 rounded-2xl border border-[#dbe7f7] bg-white p-3">
        <div className="text-xs font-bold text-slate-700">Animation Clip Mapping</div>
        {actions.map((action) => (
          <div key={action.id} className="flex items-center justify-between gap-2 text-xs">
            <span className="truncate text-slate-600">{action.label}</span>
            <select
              value={clipMapping[action.id] ?? ''}
              onChange={(e) => onUpdateClipMapping(action.id, e.target.value || null)}
              aria-label={`Map clip for ${action.label}`}
              className="max-w-[175px] rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] px-2 py-1 font-mono text-[11px] text-slate-700 outline-none focus:border-[#3978D5]"
            >
              <option value="">-- Unmapped --</option>
              {diagnostics.animationNames.map((clipName) => (
                <option key={clipName} value={clipName}>
                  {clipName}
                </option>
              ))}
            </select>
          </div>
        ))}
      </div>
    </div>
  );
}
