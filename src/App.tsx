import { BookOpen, Box, Check, ChevronDown, Code2, FolderUp, Shield } from 'lucide-react';
import { useEffect, useRef, useState } from 'react';
import { AnimationControls } from './components/AnimationControls/AnimationControls';
import { CodeExecutionWindow } from './components/CodeExecutionWindow/CodeExecutionWindow';
import { ExplanationPanel } from './components/ExplanationPanel/ExplanationPanel';
import { GLBUploader } from './components/GLBUploader/GLBUploader';
import { ObjectInspector } from './components/ObjectInspector/ObjectInspector';
import { SceneViewer } from './components/SceneViewer/SceneViewer';
import { useModuleExplorer } from './hooks/useModuleExplorer';
import { getModuleById, REGISTERED_MODULES } from './modules/registry';

type RightTab = 'learn' | 'code' | 'inspect' | 'glb';

export function App() {
  const [selectedModuleId, setSelectedModuleId] = useState<string>(REGISTERED_MODULES[0].id);
  const [activeTab, setActiveTab] = useState<RightTab>('learn');
  const [dropdownOpen, setDropdownOpen] = useState(false);
  const [externalStepTrigger, setExternalStepTrigger] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);
  const dropdownRef = useRef<HTMLDivElement>(null);

  const activeModule = getModuleById(selectedModuleId);
  const explorer = useModuleExplorer(activeModule);

  useEffect(() => {
    if (!dropdownOpen) return;
    const handlePointerDown = (event: MouseEvent) => {
      if (dropdownRef.current && !dropdownRef.current.contains(event.target as Node)) {
        setDropdownOpen(false);
      }
    };
    const handleKeyDown = (event: KeyboardEvent) => {
      if (event.key === 'Escape') setDropdownOpen(false);
    };
    window.addEventListener('mousedown', handlePointerDown);
    window.addEventListener('keydown', handleKeyDown);
    return () => {
      window.removeEventListener('mousedown', handlePointerDown);
      window.removeEventListener('keydown', handleKeyDown);
    };
  }, [dropdownOpen]);

  return (
    <div className="flex min-h-screen flex-col bg-[#F4F8FF] text-slate-800 lg:h-screen lg:overflow-hidden">
      {/* Bright Friendly Header */}
      <header className="relative z-30 shrink-0 border-b border-[#dbe7f7] bg-[#FFFDF7]/95 px-4 py-2.5 shadow-sm">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-2.5">
            <div className="flex h-8 w-8 items-center justify-center rounded-xl bg-[#3978D5] text-white shadow-sm">
              <Shield className="h-4 w-4" />
            </div>
            <div className="text-sm font-bold tracking-tight text-slate-800">
              OWASP <span className="font-medium text-[#3978D5]">3D Story Explorer</span>
            </div>
          </div>

          {/* Single-Column Dropdown Module Selector */}
          <div ref={dropdownRef} className="relative w-full max-w-md sm:w-auto sm:min-w-[360px]">
            <button
              type="button"
              aria-haspopup="listbox"
              aria-expanded={dropdownOpen}
              onClick={() => setDropdownOpen((open) => !open)}
              className="flex w-full items-center justify-between gap-3 rounded-xl border border-[#dbe7f7] bg-[#F4F8FF] px-3.5 py-2 text-left text-xs font-semibold text-slate-800 shadow-sm transition hover:border-[#56B4E9] hover:bg-white focus:outline-none focus:ring-2 focus:ring-[#3978D5]/30"
            >
              <span className="flex min-w-0 items-center gap-2">
                <span className="shrink-0 rounded-md bg-[#3978D5] px-1.5 py-0.5 font-mono text-[11px] font-bold text-white">
                  {activeModule.owaspCode}
                </span>
                <span className="truncate">{activeModule.title}</span>
              </span>
              <ChevronDown
                className={`h-4 w-4 shrink-0 text-slate-500 transition-transform ${
                  dropdownOpen ? 'rotate-180 text-[#3978D5]' : ''
                }`}
              />
            </button>

            {dropdownOpen && (
              <div
                role="listbox"
                aria-label="Select Vulnerability Module"
                className="absolute left-0 right-0 z-50 mt-1.5 flex max-h-[70vh] flex-col gap-0.5 overflow-y-auto rounded-xl border border-[#dbe7f7] bg-white p-1.5 shadow-xl sm:min-w-[400px]"
              >
                {REGISTERED_MODULES.map((mod) => {
                  const isSelected = mod.id === activeModule.id;
                  return (
                    <button
                      key={mod.id}
                      type="button"
                      role="option"
                      aria-selected={isSelected}
                      onClick={() => {
                        setSelectedModuleId(mod.id);
                        setDropdownOpen(false);
                      }}
                      className={`flex w-full items-center justify-between gap-2.5 rounded-lg px-3 py-2 text-left text-xs transition ${
                        isSelected
                          ? 'bg-[#3978D5] font-semibold text-white shadow-sm'
                          : 'font-medium text-slate-700 hover:bg-[#F4F8FF] hover:text-slate-900'
                      }`}
                    >
                      <span className="flex min-w-0 items-center gap-2">
                        <span
                          className={`shrink-0 rounded px-1.5 py-0.5 font-mono text-[10px] font-bold ${
                            isSelected ? 'bg-white/20 text-white' : 'bg-slate-100 text-slate-600'
                          }`}
                        >
                          {mod.owaspCode}
                        </span>
                        <span className="truncate">{mod.title}</span>
                      </span>
                      {isSelected && <Check className="h-3.5 w-3.5 shrink-0 text-white" />}
                    </button>
                  );
                })}
              </div>
            )}
          </div>

          <div className="flex items-center gap-2.5">
            <div className="flex items-center gap-2 rounded-full border border-[#dbe7f7] bg-[#F4F8FF] px-3 py-1 text-xs font-semibold text-slate-700">
              <span>Progress</span>
              <span className="text-[#36B37E]">{explorer.progressPercent}%</span>
            </div>
          </div>
        </div>
      </header>

      {/* Single-Viewport Studio Workspace */}
      <main className="grid flex-1 min-h-0 lg:grid-cols-12">
        {/* Left Stage: Bright 3D Story Scene + Controls */}
        <section className="flex min-h-0 flex-col gap-3 p-3 lg:col-span-7 xl:col-span-8">
          <div className="min-h-[340px] flex-1">
            <SceneViewer
              loadedAsset={explorer.loadedAsset}
              loadProgress={explorer.loadProgress}
              diagnostics={explorer.diagnostics}
              animController={explorer.animController}
              interactionManager={explorer.interactionManager}
              activePreset={explorer.activePreset}
              cameraPresets={activeModule.cameraPresets}
              hotspots={activeModule.inSceneHotspots}
              activeActionId={explorer.playback.activeActionId}
              onTriggerAction={explorer.triggerAction}
              onStepCode={() => {
                setActiveTab('code');
                setExternalStepTrigger((c) => c + 1);
              }}
              onSelectPreset={explorer.setActivePreset}
              focusObjectTarget={explorer.focusObjectTarget}
              hoveredObject={explorer.hoveredObject}
              onSelectObject={(meta) => {
                explorer.selectObjectMetadata(meta, true);
                if (meta) setActiveTab('inspect');
              }}
              onHoverObject={explorer.setHoveredObject}
              onOpenUploader={() => {
                setActiveTab('glb');
                fileInputRef.current?.click();
              }}
              onReloadPublic={() => void explorer.loadFromPublicPath()}
            />
          </div>

          <div className="shrink-0">
            <AnimationControls
              actions={activeModule.actions}
              clipMapping={explorer.clipMapping}
              playback={explorer.playback}
              activeEvent={explorer.activeTimelineEvent}
              isAssetLoaded={Boolean(explorer.loadedAsset)}
              onTriggerAction={explorer.triggerAction}
              onPause={() => explorer.animController.pause()}
              onResume={() => explorer.animController.resume()}
              onStop={() => explorer.animController.stop()}
              onReplay={() => explorer.animController.replay()}
              onSeek={(t) => explorer.animController.seek(t)}
              onSpeedChange={(spd) => explorer.animController.setSpeed(spd)}
              onLoopToggle={(loop) => explorer.animController.setLoop(loop)}
            />
          </div>
        </section>

        {/* Right Educational & Code Stepper Rail */}
        <aside className="flex min-h-0 flex-col border-t border-[#dbe7f7] bg-[#FFFDF7]/90 lg:col-span-5 lg:border-l lg:border-t-0 xl:col-span-4">
          <div className="grid shrink-0 grid-cols-4 gap-1 border-b border-[#dbe7f7] bg-[#F4F8FF]/70 p-2">
            {[
              { id: 'learn' as const, label: 'Learn', icon: BookOpen },
              { id: 'code' as const, label: 'Code & Step', icon: Code2 },
              { id: 'inspect' as const, label: '3D Nodes', icon: Box },
              { id: 'glb' as const, label: 'GLB', icon: FolderUp },
            ].map((tab) => {
              const Icon = tab.icon;
              const active = activeTab === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  onClick={() => setActiveTab(tab.id)}
                  className={`inline-flex items-center justify-center gap-1.5 rounded-xl px-2 py-2 text-xs font-semibold transition ${
                    active
                      ? 'bg-[#3978D5] text-white shadow-sm'
                      : 'text-slate-600 hover:bg-white hover:text-slate-900'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{tab.label}</span>
                </button>
              );
            })}
          </div>

          <div className="flex-1 overflow-y-auto p-3.5">
            {activeTab === 'learn' && (
              <ExplanationPanel
                sections={activeModule.educationalSections}
                threeLevelGuide={activeModule.threeLevelGuide}
                codeComparison={activeModule.codeComparison}
                quiz={activeModule.quiz}
                visitedSectionIds={explorer.visitedSectionIds}
                isAssetLoaded={Boolean(explorer.loadedAsset)}
                onVisitSection={explorer.markSectionVisited}
                onTriggerLinkedAction={(actionId) => explorer.triggerAction(actionId)}
                onQuizScoreChange={explorer.setQuizCorrectCount}
              />
            )}

            {activeTab === 'code' && activeModule.codeExecutionPresets && (
              <CodeExecutionWindow
                moduleId={activeModule.id}
                presets={activeModule.codeExecutionPresets}
                isAssetLoaded={Boolean(explorer.loadedAsset)}
                externalStepTrigger={externalStepTrigger}
                onExecuteLine={(line) =>
                  explorer.executeCodeLine(line.actionId, line.seekSec, line.highlightObjects)
                }
                onResetExecution={explorer.clearCodeStep}
              />
            )}

            {activeTab === 'inspect' && (
              <ObjectInspector
                selectedObject={explorer.selectedObject}
                allExpectedObjects={activeModule.expectedObjects}
                missingObjectNames={explorer.diagnostics.missingExpectedObjects}
                isAssetLoaded={Boolean(explorer.loadedAsset)}
                onSelectObject={(meta) => explorer.selectObjectMetadata(meta, true)}
                onClose={() => explorer.selectObjectMetadata(null, false)}
              />
            )}

            {activeTab === 'glb' && (
              <GLBUploader
                diagnostics={explorer.diagnostics}
                actions={activeModule.actions}
                clipMapping={explorer.clipMapping}
                defaultGlbPath={activeModule.defaultGlbPath}
                onUploadFile={explorer.loadFromFile}
                onLoadPublicPath={() => explorer.loadFromPublicPath()}
                onUpdateClipMapping={explorer.updateClipMapping}
                fileInputRef={fileInputRef}
              />
            )}
          </div>
        </aside>
      </main>
    </div>
  );
}

export default App;
