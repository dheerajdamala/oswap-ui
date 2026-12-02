import { Activity, ArrowRight, Terminal } from 'lucide-react';
import type { AnimationControllerSnapshot } from '../../engine/AnimationController';
import type { TimelineEvent } from '../../modules/types';

export interface TimelineProps {
  playback: AnimationControllerSnapshot;
  eventsForActiveAction: TimelineEvent[];
  activeEvent: TimelineEvent | null;
  onSeek: (timeSec: number) => void;
}

const STATUS_BADGE: Record<'ok' | 'warn' | 'danger' | 'blocked', string> = {
  ok: 'border-emerald-500/40 bg-emerald-500/15 text-emerald-300',
  warn: 'border-amber-500/40 bg-amber-500/15 text-amber-300',
  danger: 'border-red-500/40 bg-red-500/15 text-red-300',
  blocked: 'border-cyan-400/50 bg-cyan-500/15 text-cyan-200',
};

export function Timeline({
  playback,
  eventsForActiveAction,
  activeEvent,
  onSeek,
}: TimelineProps) {
  const duration = playback.duration > 0 ? playback.duration : 7.5;
  const pct = Math.min(100, Math.max(0, (playback.currentTime / duration) * 100));

  return (
    <div className="glass-panel rounded-2xl p-4 shadow-xl">
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <Activity className="h-4 w-4 text-cyan-400" />
          <span className="text-sm font-semibold text-white">Synchronized Event Timeline</span>
          {playback.activeClipName && (
            <span className="rounded-md bg-slate-800/90 px-2 py-0.5 font-mono text-[11px] text-cyan-300">
              {playback.activeClipName}
            </span>
          )}
        </div>
        <span className="font-mono text-xs text-slate-400">
          {playback.currentTime.toFixed(2)}s / {duration.toFixed(2)}s
        </span>
      </div>

      {/* Scrubbable Timeline Bar + Event Markers */}
      <div className="relative mt-4">
        <input
          type="range"
          min={0}
          max={duration}
          step={0.05}
          value={Math.min(playback.currentTime, duration)}
          disabled={!playback.activeClipName}
          onChange={(e) => onSeek(Number(e.target.value))}
          aria-label="Animation timeline scrubber"
          className="h-2 w-full cursor-pointer appearance-none rounded-lg bg-slate-800 accent-cyan-400 disabled:cursor-not-allowed disabled:opacity-40"
        />
        <div
          className="pointer-events-none mt-1 h-0.5 rounded-full bg-gradient-to-r from-cyan-400 to-blue-500 transition-all"
          style={{ width: `${pct}%` }}
        />

        {eventsForActiveAction.length > 0 && (
          <div className="mt-3 grid gap-2 sm:grid-cols-2 lg:grid-cols-4">
            {eventsForActiveAction.map((ev) => {
              const isCurrent = activeEvent?.id === ev.id;
              return (
                <button
                  key={ev.id}
                  type="button"
                  onClick={() => onSeek(ev.timestampSec + 0.05)}
                  className={`rounded-xl border p-2.5 text-left transition ${
                    isCurrent
                      ? 'border-cyan-400/70 bg-cyan-500/15 text-white'
                      : 'border-borderSubtle bg-obsidian/60 text-slate-400 hover:border-slate-600 hover:text-slate-200'
                  }`}
                >
                  <div className="font-mono text-[10px] text-cyan-300">
                    {ev.timestampSec.toFixed(1)}s – {ev.endTimestampSec.toFixed(1)}s
                  </div>
                  <div className="mt-0.5 text-xs font-semibold leading-snug">{ev.title}</div>
                </button>
              );
            })}
          </div>
        )}
      </div>

      {/* Live Caption + HTTP Telemetry Strip */}
      {activeEvent ? (
        <div className="mt-4 grid gap-3 border-t border-borderSubtle pt-4 lg:grid-cols-5">
          <div className="lg:col-span-3">
            <div className="font-mono text-[11px] uppercase tracking-wider text-cyan-400">
              Live Educational Caption
            </div>
            <h4 className="mt-1 text-sm font-semibold text-white">{activeEvent.title}</h4>
            <p className="mt-1 text-sm leading-relaxed text-slate-300">{activeEvent.caption}</p>
            {activeEvent.highlightObjects.length > 0 && (
              <div className="mt-2 flex flex-wrap items-center gap-1.5">
                <span className="text-[11px] text-slate-500">Highlighted 3D Nodes:</span>
                {activeEvent.highlightObjects.map((name) => (
                  <span
                    key={name}
                    className="rounded bg-slate-800/90 px-1.5 py-0.5 font-mono text-[11px] text-cyan-200"
                  >
                    {name}
                  </span>
                ))}
              </div>
            )}
          </div>

          {activeEvent.httpRequest && (
            <div className="rounded-xl border border-borderSubtle bg-obsidian/90 p-3 font-mono text-xs lg:col-span-2">
              <div className="flex items-center justify-between gap-2">
                <span className="inline-flex items-center gap-1.5 text-[11px] text-slate-400">
                  <Terminal className="h-3.5 w-3.5 text-cyan-400" />
                  HTTP Request Telemetry
                </span>
                <span
                  className={`rounded-full border px-2 py-0.5 text-[10px] font-semibold ${
                    STATUS_BADGE[activeEvent.httpRequest.statusTone]
                  }`}
                >
                  {activeEvent.httpRequest.status}
                </span>
              </div>
              <div className="mt-2 flex items-center gap-1.5 text-cyan-200">
                <span className="rounded bg-cyan-500/20 px-1.5 py-0.5 text-[10px] font-bold text-cyan-300">
                  {activeEvent.httpRequest.method}
                </span>
                <span className="truncate">{activeEvent.httpRequest.endpoint}</span>
              </div>
              <div className="mt-1.5 flex items-center gap-1.5 text-[11px] text-slate-400">
                <span>{activeEvent.httpRequest.actor}</span>
                <ArrowRight className="h-3 w-3 text-slate-600" />
                <span className="text-slate-300">{activeEvent.httpRequest.sessionUser}</span>
              </div>
              {activeEvent.httpRequest.bodyPreview && (
                <pre className="mt-2 overflow-x-auto rounded bg-slate-950/90 p-2 text-[10px] text-slate-300">
                  {activeEvent.httpRequest.bodyPreview}
                </pre>
              )}
            </div>
          )}
        </div>
      ) : (
        <div className="mt-3 border-t border-borderSubtle pt-3 text-xs text-slate-400">
          Select one of the five scenarios above (e.g., <strong className="text-slate-200">Normal Access</strong> or{' '}
          <strong className="text-slate-200">Launch Attack</strong>) to play its Blender animation and synchronize
          captions, 3D highlights, and HTTP telemetry.
        </div>
      )}
    </div>
  );
}
