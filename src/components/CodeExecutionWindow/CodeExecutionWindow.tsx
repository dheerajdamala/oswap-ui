import { Pause, Play, RotateCcw, ShieldAlert, ShieldCheck, StepForward } from 'lucide-react';
import { useEffect, useMemo, useState } from 'react';
import type { CodeExecutionLineSpec, CodeExecutionPreset } from '../../modules/types';

export interface CodeExecutionWindowProps {
  moduleId: string;
  presets: CodeExecutionPreset[];
  isAssetLoaded: boolean;
  externalStepTrigger: number;
  onExecuteLine: (line: CodeExecutionLineSpec, customInput: string) => void;
  onResetExecution: () => void;
}

function analyzeSqlInput(input: string, mode: 'vulnerable' | 'fixed') {
  const lower = input.toLowerCase();
  const hasQuote = input.includes("'") || input.includes('"');
  const hasUnion = /\bunion\b/i.test(lower);
  const hasTautology = /\bor\b\s+['"]?\d+['"]?\s*=\s*['"]?\d+['"]?|\bor\b\s+true/i.test(lower);
  const hasComment = input.includes('--') || input.includes('/*');

  if (mode === 'fixed') {
    return {
      verdict: 'Safe (Bound as Text)',
      tone: 'fixed' as const,
      suggestedActionId: 'fix-parameterized',
    };
  }
  if (hasUnion) {
    return { verdict: 'UNION Dump', tone: 'sqli' as const, suggestedActionId: 'show-db-dump' };
  }
  if (input.includes(';') || (hasQuote && (hasTautology || hasComment))) {
    return { verdict: 'SQL Breakout', tone: 'sqli' as const, suggestedActionId: 'launch-sqli' };
  }
  return { verdict: 'Normal Input', tone: 'safe' as const, suggestedActionId: 'normal-login' };
}

export function CodeExecutionWindow({
  moduleId,
  presets,
  isAssetLoaded,
  externalStepTrigger,
  onExecuteLine,
  onResetExecution,
}: CodeExecutionWindowProps) {
  const [selectedPresetId, setSelectedPresetId] = useState<string>(presets[0]?.id ?? '');
  const [customInput, setCustomInput] = useState<string>(presets[0]?.defaultInput ?? '');
  const [customCodeLines, setCustomCodeLines] = useState<string>('');
  const [activeLineIndex, setActiveLineIndex] = useState<number>(-1);
  const [isAutoStepping, setIsAutoStepping] = useState<boolean>(false);

  const activePreset = useMemo(
    () => presets.find((p) => p.id === selectedPresetId) ?? presets[0],
    [presets, selectedPresetId]
  );

  useEffect(() => {
    const first = presets[0];
    setSelectedPresetId(first?.id ?? '');
    setCustomInput(first?.defaultInput ?? '');
    setCustomCodeLines(first ? first.lines.map((l) => l.code).join('\n') : '');
    setActiveLineIndex(-1);
    setIsAutoStepping(false);
  }, [moduleId, presets]);

  const handleSelectPreset = (preset: CodeExecutionPreset) => {
    setSelectedPresetId(preset.id);
    setCustomInput(preset.defaultInput);
    setCustomCodeLines(preset.lines.map((l) => l.code).join('\n'));
    setActiveLineIndex(-1);
    setIsAutoStepping(false);
  };

  const effectiveLines: CodeExecutionLineSpec[] = useMemo(() => {
    if (!activePreset) return [];
    return customCodeLines.split('\n').map((text, idx) => {
      const template = activePreset.lines[Math.min(idx, activePreset.lines.length - 1)];
      return { ...template, lineNumber: idx + 1, code: text };
    });
  }, [activePreset, customCodeLines]);

  const analysis = useMemo(() => {
    if (!activePreset || moduleId !== 'sql-injection') return null;
    return analyzeSqlInput(customInput, activePreset.mode);
  }, [activePreset, customInput, moduleId]);

  const executeIndex = (idx: number) => {
    const line = effectiveLines[idx];
    if (!line) return;
    setActiveLineIndex(idx);

    let resolvedActionId = line.actionId;
    if (moduleId === 'sql-injection' && analysis && activePreset?.mode === 'vulnerable') {
      if (analysis.tone === 'safe') {
        resolvedActionId = 'normal-login';
      } else if (idx >= effectiveLines.length - 2 && analysis.suggestedActionId === 'show-db-dump') {
        resolvedActionId = 'show-db-dump';
      }
    }
    onExecuteLine({ ...line, actionId: resolvedActionId }, customInput);
  };

  const handleStepNext = () => {
    if (effectiveLines.length === 0) return;
    const nextIdx = activeLineIndex + 1 < effectiveLines.length ? activeLineIndex + 1 : 0;
    executeIndex(nextIdx);
  };

  useEffect(() => {
    if (externalStepTrigger > 0) handleStepNext();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [externalStepTrigger]);

  useEffect(() => {
    if (!isAutoStepping || effectiveLines.length === 0) return;
    const timer = window.setInterval(() => {
      setActiveLineIndex((prev) => {
        const next = prev + 1;
        if (next >= effectiveLines.length) {
          setIsAutoStepping(false);
          return prev;
        }
        const line = effectiveLines[next];
        if (line) onExecuteLine(line, customInput);
        return next;
      });
    }, 1500);
    return () => window.clearInterval(timer);
  }, [isAutoStepping, effectiveLines, customInput, onExecuteLine]);

  if (!activePreset) return null;

  const activeLine = activeLineIndex >= 0 ? effectiveLines[activeLineIndex] : null;
  const renderedQuery = activePreset.queryTemplate.replace('{{INPUT}}', customInput);

  return (
    <div className="space-y-3">
      {/* Preset Pills */}
      <div className="flex flex-wrap gap-1.5">
        {presets.map((preset) => (
          <button
            key={preset.id}
            type="button"
            onClick={() => handleSelectPreset(preset)}
            className={`rounded-xl border-2 px-2.5 py-1 text-xs font-semibold transition ${
              preset.id === activePreset.id
                ? preset.mode === 'fixed'
                  ? 'border-[#36B37E] bg-[#68D391]/25 text-[#135A3C]'
                  : 'border-[#FF9F43] bg-[#FFD166]/35 text-[#8A4600]'
                : 'border-[#dbe7f7] bg-white text-slate-600 hover:border-[#56B4E9]'
            }`}
          >
            {preset.label}
          </button>
        ))}
      </div>

      {/* Input Payload Box */}
      <div className="space-y-1">
        <div className="flex items-center justify-between">
          <label htmlFor="payload-input" className="text-xs font-semibold text-slate-600">
            {moduleId === 'sql-injection' ? 'Try Custom Input / Payload' : 'Test Value'}
          </label>
          {analysis && (
            <span
              className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-[11px] font-semibold ${
                analysis.tone === 'sqli'
                  ? 'bg-[#FF6B6B]/20 text-[#9B1C1C]'
                  : analysis.tone === 'fixed'
                    ? 'bg-[#68D391]/30 text-[#135A3C]'
                    : 'bg-[#56B4E9]/20 text-[#1D5F96]'
              }`}
            >
              {analysis.tone === 'fixed' ? (
                <ShieldCheck className="h-3.5 w-3.5" />
              ) : (
                <ShieldAlert className="h-3.5 w-3.5" />
              )}
              {analysis.verdict}
            </span>
          )}
        </div>
        <input
          id="payload-input"
          type="text"
          value={customInput}
          onChange={(e) => setCustomInput(e.target.value)}
          className="w-full rounded-xl border border-[#cbdcf4] bg-white px-3 py-2 font-mono text-xs text-slate-800 shadow-inner outline-none focus:border-[#3978D5]"
        />
      </div>

      {/* Stepper Controls */}
      <div className="flex items-center gap-2">
        <button
          type="button"
          disabled={!isAssetLoaded}
          onClick={handleStepNext}
          className="inline-flex flex-1 items-center justify-center gap-1.5 rounded-xl bg-[#3978D5] px-3 py-2 text-xs font-semibold text-white shadow-sm hover:bg-[#2c66be] disabled:opacity-40"
        >
          <StepForward className="h-3.5 w-3.5" />
          Step Next Line
        </button>
        <button
          type="button"
          disabled={!isAssetLoaded}
          onClick={() => {
            if (!isAutoStepping && activeLineIndex < 0) executeIndex(0);
            setIsAutoStepping((v) => !v);
          }}
          className="inline-flex items-center gap-1 rounded-xl border border-[#dbe7f7] bg-white px-3 py-2 text-xs font-semibold text-slate-700 hover:border-[#56B4E9] disabled:opacity-40"
        >
          {isAutoStepping ? <Pause className="h-3.5 w-3.5" /> : <Play className="h-3.5 w-3.5" />}
          {isAutoStepping ? 'Pause' : 'Auto'}
        </button>
        <button
          type="button"
          onClick={() => {
            setActiveLineIndex(-1);
            setIsAutoStepping(false);
            onResetExecution();
          }}
          aria-label="Reset execution"
          className="rounded-xl border border-[#dbe7f7] bg-white p-2 text-slate-500 hover:text-slate-800"
        >
          <RotateCcw className="h-3.5 w-3.5" />
        </button>
      </div>

      {/* Line-by-Line Code */}
      <div className="rounded-xl border border-[#dbe7f7] bg-white p-2.5 font-mono text-[11px]">
        {effectiveLines.map((line, idx) => {
          const isActive = idx === activeLineIndex;
          const isExecuted = activeLineIndex >= 0 && idx < activeLineIndex;
          return (
            <button
              key={line.lineNumber}
              type="button"
              disabled={!isAssetLoaded}
              onClick={() => {
                setIsAutoStepping(false);
                executeIndex(idx);
              }}
              className={`flex w-full items-center gap-2 rounded-lg px-2 py-1.5 text-left transition ${
                isActive
                  ? 'bg-[#56B4E9]/20 font-semibold text-[#195385]'
                  : isExecuted
                    ? 'text-slate-700'
                    : 'text-slate-500 hover:bg-[#F4F8FF] hover:text-slate-800'
              }`}
            >
              <span className="w-3 text-[#3978D5]">{isActive ? '▶' : isExecuted ? '✓' : ''}</span>
              <span className="w-4 select-none text-right text-slate-400">{line.lineNumber}</span>
              <span className="truncate">{line.code}</span>
            </button>
          );
        })}

        <details className="mt-2 border-t border-slate-100 pt-1.5">
          <summary className="cursor-pointer px-2 text-[11px] font-sans font-medium text-[#3978D5] hover:underline">
            Edit or paste custom code
          </summary>
          <textarea
            value={customCodeLines}
            onChange={(e) => setCustomCodeLines(e.target.value)}
            rows={Math.max(4, effectiveLines.length)}
            spellCheck={false}
            className="mt-1.5 w-full rounded-lg border border-[#dbe7f7] bg-[#F4F8FF] p-2 text-[11px] text-slate-800 outline-none focus:border-[#3978D5]"
          />
        </details>
      </div>

      {/* Live Constructed Query + Step Story */}
      <div className="space-y-2 rounded-xl border border-[#dbe7f7] bg-white p-3">
        <div className="text-[11px] font-semibold uppercase tracking-wide text-slate-400">
          What the Server Builds
        </div>
        <pre className="overflow-x-auto rounded-lg bg-[#F4F8FF] p-2.5 font-mono text-[11px] text-slate-800">
          {renderedQuery}
        </pre>

        {activeLine && (
          <div className="space-y-2 border-t border-slate-100 pt-2">
            <p className="text-xs leading-relaxed text-slate-700">{activeLine.explanation}</p>
            <div className="space-y-1 rounded-lg bg-[#F4F8FF] p-2.5 font-mono text-[11px]">
              {Object.entries(activeLine.variableState).map(([k, v]) => (
                <div key={k} className="flex justify-between gap-2">
                  <span className="font-semibold text-[#3978D5]">{k}</span>
                  <span className="truncate text-slate-700">{v}</span>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
