import { BookOpen, Box, Code2, FolderUp, Layers, Shield } from 'lucide-react';
import { useRef, useState } from 'react';
import { AnimationControls } from './components/AnimationControls/AnimationControls';
import { CodeExecutionWindow } from './components/CodeExecutionWindow/CodeExecutionWindow';
import { ExplanationPanel } from './components/ExplanationPanel/ExplanationPanel';
import { GLBUploader } from './components/GLBUploader/GLBUploader';
import { ObjectInspector } from './components/ObjectInspector/ObjectInspector';
import { SceneViewer } from './components/SceneViewer/SceneViewer';
import { useModuleExplorer } from './hooks/useModuleExplorer';
import { getModuleById, OWASP_2025_ROADMAP, REGISTERED_MODULES } from './modules/registry';

type RightTab = 'learn' | 'code' | 'inspect' | 'glb';

export function App() {
  const [selectedModuleId, setSelectedModuleId] = useState<string>(REGISTERED_MODULES[1].id);
  const [activeTab, setActiveTab] = useState<RightTab>('learn');
  const [showRoadmap, setShowRoadmap] = useState(false);
  const [externalStepTrigger, setExternalStepTrigger] = useState(0);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const activeModule = getModuleById(selectedModuleId);
  const explorer = useModuleExplorer(activeModule);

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

          {/* Active Module Switcher */}
          <div className="flex flex-wrap items-center gap-1 rounded-xl border border-[#dbe7f7] bg-[#F4F8FF] p-1">
            {REGISTERED_MODULES.map((mod) => {
              const isSelected = mod.id === activeModule.id;
              return (
                <button
                  key={mod.id}
                  type="button"
                  onClick={() => setSelectedModuleId(mod.id)}
                  className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                    isSelected
                      ? 'bg-[#3978D5] text-white shadow-sm'
                      : 'text-slate-600 hover:bg-white hover:text-slate-900'
                  }`}
                >
                  <span className="font-mono text-[11px]">{mod.owaspCode}</span> · {mod.title}
                </button>
              );
            })}
          </div>

          <div className="flex items-center gap-2.5">
            <div className="flex items-center gap-2 rounded-full border border-[#dbe7f7] bg-[#F4F8FF] px-3 py-1 text-xs font-semibold text-slate-700">
              <span>Progress</span>
              <span className="text-[#36B37E]">{explorer.progressPercent}%</span>
            </div>
            <button
              type="button"
              onClick={() => setShowRoadmap((v) => !v)}
              className="inline-flex items-center gap-1.5 rounded-xl border border-[#dbe7f7] bg-white px-3 py-1.5 text-xs font-semibold text-slate-700 hover:border-[#56B4E9]"
            >
              <Layers className="h-3.5 w-3.5 text-[#9277D8]" />
              Roadmap ({REGISTERED_MODULES.length}/20)
            </button>
          </div>
        </div>

        {/* 20-Module Roadmap Drawer */}
        {showRoadmap && (
          <div className="mt-2.5 max-h-[65vh] overflow-y-auto border-t border-[#e5eefb] pt-3 pb-2">
            <div className="space-y-3">
              <div>
                <div className="mb-1.5 flex items-center justify-between text-xs font-semibold text-slate-600">
                  <span>Official OWASP Top 10:2025</span>
                  <span className="text-[#3978D5]">
                    Plus dedicated lesson: SQL Injection (Completed)
                  </span>
                </div>
                <div className="grid gap-1.5 sm:grid-cols-2 md:grid-cols-5">
                  {OWASP_2025_ROADMAP.filter((i) => i.category === 'owasp-top-10').map((item) => {
                    const isActive = item.id === activeModule.id;
                    const isCompleted = item.status === 'completed';
                    return (
                      <button
                        key={item.id}
                        type="button"
                        disabled={!isCompleted}
                        onClick={() => {
                          if (isCompleted) {
                            setSelectedModuleId(item.id);
                            setShowRoadmap(false);
                          }
                        }}
                        className={`rounded-xl border p-2 text-left text-xs transition ${
                          isActive
                            ? 'border-[#3978D5] bg-[#56B4E9]/20 text-[#195385]'
                            : isCompleted
                              ? 'border-[#dbe7f7] bg-white text-slate-800 hover:border-[#56B4E9]'
                              : 'cursor-not-allowed border-slate-200/70 bg-slate-50 text-slate-400'
                        }`}
                      >
                        <div className="flex justify-between font-mono text-[10px]">
                          <span>{item.owaspCode}</span>
                          <span className={isCompleted ? 'font-bold text-[#36B37E]' : ''}>
                            {item.status}
                          </span>
                        </div>
                        <div className="mt-0.5 truncate font-semibold">{item.title}</div>
                      </button>
                    );
                  })}
                </div>
              </div>

              <div>
                <div className="mb-1.5 text-xs font-semibold text-slate-500">
                  Additional 10 Vulnerability Lessons (Supplementary — Outside Official Top 10)
                </div>
                <div className="grid gap-1.5 sm:grid-cols-2 md:grid-cols-5">
                  {OWASP_2025_ROADMAP.filter((i) => i.category === 'additional-lesson').map((item) => (
                    <div
                      key={item.id}
                      className="rounded-xl border border-slate-200/70 bg-slate-50 p-2 text-left text-xs text-slate-400"
                    >
                      <div className="flex justify-between font-mono text-[10px]">
                        <span>{item.owaspCode}</span>
                        <span>{item.status}</span>
                      </div>
                      <div className="mt-0.5 truncate font-medium">{item.title}</div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        )}
      </header>

      {/* Single-Viewport Studio Workspace */}
      <main className="grid flex-1 min-h-0 lg:grid-cols-12">
        {/* Left Stage: Bright 3D Story Scene + Controls */}
        <section className="flex min-h-0 flex-col gap-3 p-3 lg:col-span-7 xl:col-span-8">
          <div className="min-h-[340px] flex-1">
            <SceneViewer
              loadedAsset={explorer.loadedAsset}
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
