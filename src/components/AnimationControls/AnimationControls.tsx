import { Pause, Play, Repeat, RotateCcw, Square } from 'lucide-react';
import type { AnimationControllerSnapshot } from '../../engine/AnimationController';
import type { ActionTone, ModuleActionSpec, TimelineEvent } from '../../modules/types';

export interface AnimationControlsProps {
  actions: ModuleActionSpec[];
  clipMapping: Record<string, string | null>;
  playback: AnimationControllerSnapshot;
  activeEvent: TimelineEvent | null;
  isAssetLoaded: boolean;
  onTriggerAction: (actionId: string) => void;
  onPause: () => void;
  onResume: () => void;
  onStop: () => void;
  onReplay: () => void;
  onSeek: (timeSec: number) => void;
  onSpeedChange: (speed: number) => void;
  onLoopToggle: (loop: boolean) => void;
}

const ACTIVE_TONE: Record<ActionTone, string> = {
  cyan: 'border-[#56B4E9] bg-[#56B4E9]/20 text-[#195385] shadow-sm',
  amber: 'border-[#FF9F43] bg-[#FFD166]/35 text-[#8A4600] shadow-sm',
  red: 'border-[#FF6B6B] bg-[#FF6B6B]/20 text-[#9B1C1C] shadow-sm',
  emerald: 'border-[#36B37E] bg-[#68D391]/30 text-[#125C3D] shadow-sm',
  blue: 'border-[#9277D8] bg-[#B8A1E3]/30 text-[#492F8C] shadow-sm',
};

export function AnimationControls({
  actions,
  clipMapping,
  playback,
  activeEvent,
  isAssetLoaded,
  onTriggerAction,
  onPause,
  onResume,
  onStop,
  onReplay,
  onSeek,
  onSpeedChange,
  onLoopToggle,
}: AnimationControlsProps) {
  const duration = playback.duration > 0 ? playback.duration : 7.5;

  return (
    <div className="edu-card rounded-2xl p-3">
      {/* 5 Friendly Scenario Buttons */}
      <div className="grid grid-cols-2 gap-2 sm:grid-cols-5">
        {actions.map((action, idx) => {
          const isActive = playback.activeActionId === action.id;
          const disabled = !isAssetLoaded || !clipMapping[action.id];
          return (
            <button
              key={action.id}
              type="button"
              disabled={disabled}
              onClick={() => onTriggerAction(action.id)}
              title={action.description}
              className={`flex items-center justify-between rounded-xl border-2 px-3 py-2 text-left text-xs font-semibold transition ${
                isActive
                  ? ACTIVE_TONE[action.tone]
                  : 'border-[#e5eefb] bg-[#F4F8FF] text-slate-700 hover:border-[#56B4E9] hover:bg-white'
              } ${disabled ? 'cursor-not-allowed opacity-45' : ''}`}
            >
              <span className="truncate">{action.label}</span>
              <span className="ml-1.5 rounded-full bg-white/80 px-1.5 py-0.5 font-mono text-[10px] text-slate-500">
                {idx + 1}
              </span>
            </button>
          );
        })}
      </div>

      {/* Transport + Scrubber */}
      <div className="mt-2.5 flex flex-wrap items-center gap-2.5 border-t border-[#e7effb] pt-2.5">
        <div className="flex items-center gap-1">
          {playback.status === 'playing' ? (
            <button
              type="button"
              onClick={onPause}
              aria-label="Pause animation"
              className="rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-1.5 text-slate-700 hover:border-[#56B4E9]"
            >
              <Pause className="h-3.5 w-3.5" />
            </button>
          ) : (
            <button
              type="button"
              disabled={!playback.activeClipName}
              onClick={onResume}
              aria-label="Resume animation"
              className="rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-1.5 text-slate-700 hover:border-[#56B4E9] disabled:opacity-40"
            >
              <Play className="h-3.5 w-3.5" />
            </button>
          )}
          <button
            type="button"
            disabled={!playback.activeClipName}
            onClick={onReplay}
            aria-label="Replay animation"
            className="rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-1.5 text-slate-600 hover:text-slate-900 disabled:opacity-40"
          >
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
          <button
            type="button"
            disabled={!playback.activeClipName}
            onClick={onStop}
            aria-label="Stop animation"
            className="rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-1.5 text-slate-600 hover:text-slate-900 disabled:opacity-40"
          >
            <Square className="h-3.5 w-3.5" />
          </button>
        </div>

        <input
          type="range"
          min={0}
          max={duration}
          step={0.05}
          value={Math.min(playback.currentTime, duration)}
          disabled={!playback.activeClipName}
          onChange={(e) => onSeek(Number(e.target.value))}
          aria-label="Timeline scrubber"
          className="h-2 min-w-[140px] flex-1 cursor-pointer appearance-none rounded-lg bg-[#dce9fa] accent-[#3978D5] disabled:opacity-40"
        />

        <span className="font-mono text-xs font-medium text-slate-500">
          {playback.currentTime.toFixed(1)}s / {duration.toFixed(1)}s
        </span>

        <div className="flex items-center gap-0.5 rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-0.5">
          {[0.5, 1, 1.5].map((spd) => (
            <button
              key={spd}
              type="button"
              onClick={() => onSpeedChange(spd)}
              className={`rounded-md px-2 py-0.5 font-mono text-[11px] font-medium ${
                Math.abs(playback.speed - spd) < 0.01
                  ? 'bg-[#3978D5] text-white'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {spd}x
            </button>
          ))}
        </div>

        <button
          type="button"
          onClick={() => onLoopToggle(!playback.loop)}
          className={`inline-flex items-center gap-1 rounded-lg border px-2.5 py-1 text-xs font-medium ${
            playback.loop
              ? 'border-[#36B37E] bg-[#68D391]/25 text-[#145E3F]'
              : 'border-[#dbe7f7] bg-[#F4F8FF] text-slate-600'
          }`}
        >
          <Repeat className="h-3 w-3" />
          Loop
        </button>
      </div>

      {/* Synchronized Friendly Story Caption */}
      <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs">
        <span className="truncate text-slate-700">
          {activeEvent ? (
            <>
              <strong className="text-[#3978D5]">{activeEvent.title}:</strong> {activeEvent.caption}
            </>
          ) : (
            <span className="text-slate-500">
              Press any numbered button above—or click the buttons floating inside the 3D scene!
            </span>
          )}
        </span>
        {activeEvent?.httpRequest && (
          <span className="shrink-0 rounded-full border border-[#56B4E9]/50 bg-[#56B4E9]/15 px-2.5 py-0.5 font-mono text-[11px] font-semibold text-[#1D5F96]">
            {activeEvent.httpRequest.method} {activeEvent.httpRequest.endpoint} ·{' '}
            {activeEvent.httpRequest.status}
          </span>
        )}
      </div>
    </div>
  );
}
