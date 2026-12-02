import { CheckCircle2, ChevronLeft, ChevronRight, Lightbulb, Play, Shield, Terminal } from 'lucide-react';
import { useEffect, useState } from 'react';
import type {
  CodeComparisonBlock,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../../modules/types';

export interface ExplanationPanelProps {
  sections: EducationalSection[];
  threeLevelGuide?: ThreeLevelExplanation;
  codeComparison: CodeComparisonBlock;
  quiz: QuizQuestion[];
  visitedSectionIds: string[];
  isAssetLoaded: boolean;
  onVisitSection: (sectionId: string) => void;
  onTriggerLinkedAction: (actionId: string) => void;
  onQuizScoreChange: (correctCount: number) => void;
}

export function ExplanationPanel({
  sections,
  threeLevelGuide,
  codeComparison,
  quiz,
  visitedSectionIds,
  isAssetLoaded,
  onVisitSection,
  onTriggerLinkedAction,
  onQuizScoreChange,
}: ExplanationPanelProps) {
  const [subView, setSubView] = useState<'levels' | 'scenes' | 'quiz'>('levels');
  const [levelTab, setLevelTab] = useState<1 | 2 | 3>(1);
  const [lessonIdx, setLessonIdx] = useState(0);
  const [selectedAnswers, setSelectedAnswers] = useState<Record<string, number>>({});

  useEffect(() => {
    setLessonIdx(0);
    setSelectedAnswers({});
  }, [sections]);

  const activeSection = sections[lessonIdx] ?? sections[0];

  const goToLesson = (idx: number) => {
    const clamped = Math.max(0, Math.min(idx, sections.length - 1));
    setLessonIdx(clamped);
    const sec = sections[clamped];
    if (sec) onVisitSection(sec.id);
  };

  const handleSelectQuizAnswer = (questionId: string, optionIdx: number) => {
    const next = { ...selectedAnswers, [questionId]: optionIdx };
    setSelectedAnswers(next);
    const correctCount = quiz.reduce((acc, q) => acc + (next[q.id] === q.correctIndex ? 1 : 0), 0);
    onQuizScoreChange(correctCount);
  };

  return (
    <div className="space-y-3">
      {/* Top Sub-Tabs */}
      <div className="flex gap-1 rounded-xl border border-[#dbe7f7] bg-white p-1">
        {[
          { id: 'levels' as const, label: '3-Level Guide' },
          { id: 'scenes' as const, label: `Scenes (${visitedSectionIds.length}/${sections.length})` },
          { id: 'quiz' as const, label: 'Quick Quiz' },
        ].map((tab) => (
          <button
            key={tab.id}
            type="button"
            onClick={() => setSubView(tab.id)}
            className={`flex-1 rounded-lg px-2 py-1.5 text-xs font-semibold transition ${
              subView === tab.id
                ? 'bg-[#3978D5] text-white'
                : 'text-slate-600 hover:bg-[#F4F8FF] hover:text-slate-900'
            }`}
          >
            {tab.label}
          </button>
        ))}
      </div>

      {/* 3-Level Learning Guide */}
      {subView === 'levels' && threeLevelGuide && (
        <div className="space-y-3">
          <div className="grid grid-cols-3 gap-1.5">
            {[
              { lvl: 1 as const, label: 'Level 1 · Simple', icon: Lightbulb, color: 'bg-[#FFD166]/35 border-[#FF9F43] text-[#8A4600]' },
              { lvl: 2 as const, label: 'Level 2 · Tech', icon: Shield, color: 'bg-[#B8A1E3]/35 border-[#9277D8] text-[#492F8C]' },
              { lvl: 3 as const, label: 'Level 3 · Dev', icon: Terminal, color: 'bg-[#68D391]/30 border-[#36B37E] text-[#135A3C]' },
            ].map((item) => {
              const Icon = item.icon;
              const active = levelTab === item.lvl;
              return (
                <button
                  key={item.lvl}
                  type="button"
                  onClick={() => setLevelTab(item.lvl)}
                  className={`flex items-center justify-center gap-1 rounded-xl border-2 px-2 py-1.5 text-[11px] font-semibold transition ${
                    active ? item.color : 'border-[#e5eefb] bg-white text-slate-600 hover:border-[#56B4E9]'
                  }`}
                >
                  <Icon className="h-3.5 w-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </div>

          {levelTab === 1 && (
            <div className="space-y-2.5 rounded-2xl border border-[#FFD166] bg-white p-4">
              <div className="inline-block rounded-full bg-[#FFD166]/35 px-2.5 py-0.5 text-[11px] font-bold text-[#8A4600]">
                Level 1 — Simple Story
              </div>
              <h3 className="text-sm font-bold text-slate-800">{threeLevelGuide.simpleTitle}</h3>
              <p className="text-xs leading-relaxed text-slate-700">{threeLevelGuide.simpleAnalogy}</p>
              <div className="rounded-xl bg-[#F4F8FF] p-3 text-xs font-medium text-[#1D5F96]">
                {threeLevelGuide.simpleTakeaway}
              </div>
            </div>
          )}

          {levelTab === 2 && (
            <div className="space-y-2.5 rounded-2xl border border-[#B8A1E3] bg-white p-4">
              <div className="inline-block rounded-full bg-[#B8A1E3]/35 px-2.5 py-0.5 text-[11px] font-bold text-[#492F8C]">
                Level 2 — Technical Mechanism
              </div>
              <p className="text-xs leading-relaxed text-slate-700">{threeLevelGuide.technicalSummary}</p>
              <ul className="space-y-1.5">
                {threeLevelGuide.technicalMechanics.map((m) => (
                  <li key={m} className="rounded-lg bg-[#F4F8FF] p-2.5 text-xs text-slate-700">
                    {m}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {levelTab === 3 && (
            <div className="space-y-2.5">
              <div className="rounded-xl border border-[#FF6B6B]/40 bg-white p-3">
                <div className="mb-1 text-xs font-bold text-[#B42323]">
                  {codeComparison.vulnerableTitle}
                </div>
                <pre className="overflow-x-auto rounded-lg bg-[#FFF5F5] p-2.5 font-mono text-[11px] text-slate-800">
                  {codeComparison.vulnerableCode}
                </pre>
              </div>
              <div className="rounded-xl border border-[#36B37E]/50 bg-white p-3">
                <div className="mb-1 text-xs font-bold text-[#135A3C]">
                  {codeComparison.fixedTitle}
                </div>
                <pre className="overflow-x-auto rounded-lg bg-[#F2FBF6] p-2.5 font-mono text-[11px] text-slate-800">
                  {codeComparison.fixedCode}
                </pre>
              </div>
              <div className="rounded-xl border border-[#dbe7f7] bg-white p-3 text-xs">
                <div className="font-bold text-slate-800">Detection & Prevention</div>
                <ul className="mt-1.5 space-y-1 text-slate-600">
                  {threeLevelGuide.developerDetection.map((d) => (
                    <li key={d}>• Detect: {d}</li>
                  ))}
                  {threeLevelGuide.developerPrevention.map((p) => (
                    <li key={p}>• Fix: {p}</li>
                  ))}
                </ul>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Scene-by-Scene Walkthrough */}
      {subView === 'scenes' && activeSection && (
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-500">
              Scene {lessonIdx + 1} of {sections.length}
            </span>
            <div className="flex items-center gap-1">
              <button
                type="button"
                disabled={lessonIdx === 0}
                onClick={() => goToLesson(lessonIdx - 1)}
                className="rounded-lg border border-[#dbe7f7] bg-white p-1 text-slate-600 hover:text-slate-900 disabled:opacity-35"
              >
                <ChevronLeft className="h-4 w-4" />
              </button>
              <button
                type="button"
                disabled={lessonIdx === sections.length - 1}
                onClick={() => goToLesson(lessonIdx + 1)}
                className="rounded-lg border border-[#dbe7f7] bg-white p-1 text-slate-600 hover:text-slate-900 disabled:opacity-35"
              >
                <ChevronRight className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="rounded-2xl border border-[#dbe7f7] bg-white p-4">
            <div className="flex items-start justify-between gap-2">
              <h3 className="text-sm font-bold text-slate-800">{activeSection.title}</h3>
              {visitedSectionIds.includes(activeSection.id) && (
                <CheckCircle2 className="h-4 w-4 shrink-0 text-[#36B37E]" />
              )}
            </div>
            <p className="mt-1.5 text-xs leading-relaxed text-slate-600">{activeSection.summary}</p>
            <div className="mt-3 space-y-2">
              {activeSection.keyPoints.map((kp) => (
                <div key={kp.heading} className="rounded-xl bg-[#F4F8FF] p-2.5">
                  <div className="text-xs font-semibold text-slate-800">{kp.heading}</div>
                  <div className="mt-0.5 text-[11px] text-slate-600">{kp.detail}</div>
                </div>
              ))}
            </div>
            {activeSection.linkedActionId && (
              <button
                type="button"
                disabled={!isAssetLoaded}
                onClick={() => onTriggerLinkedAction(activeSection.linkedActionId!)}
                className="mt-3 inline-flex w-full items-center justify-center gap-1.5 rounded-xl bg-[#3978D5] px-3 py-2 text-xs font-semibold text-white hover:bg-[#2c66be] disabled:opacity-40"
              >
                <Play className="h-3.5 w-3.5" />
                Play Matching 3D Scene
              </button>
            )}
          </div>
        </div>
      )}

      {/* Quick Knowledge Check */}
      {subView === 'quiz' && (
        <div className="space-y-3">
          {quiz.map((q, qIdx) => {
            const chosen = selectedAnswers[q.id];
            const answered = chosen !== undefined;
            const isCorrect = chosen === q.correctIndex;
            return (
              <div key={q.id} className="rounded-2xl border border-[#dbe7f7] bg-white p-3.5">
                <div className="text-xs font-bold text-slate-800">
                  {qIdx + 1}. {q.prompt}
                </div>
                <div className="mt-2 space-y-1.5">
                  {q.options.map((opt, optIdx) => {
                    const isSelected = chosen === optIdx;
                    let cls = 'border-[#e5eefb] bg-[#F4F8FF] text-slate-700 hover:border-[#56B4E9]';
                    if (answered && isSelected && isCorrect) {
                      cls = 'border-[#36B37E] bg-[#68D391]/25 text-[#135A3C] font-semibold';
                    } else if (answered && isSelected && !isCorrect) {
                      cls = 'border-[#FF6B6B] bg-[#FF6B6B]/20 text-[#9B1C1C]';
                    } else if (answered && optIdx === q.correctIndex) {
                      cls = 'border-[#36B37E]/60 text-[#135A3C] font-medium';
                    }
                    return (
                      <button
                        key={opt}
                        type="button"
                        onClick={() => handleSelectQuizAnswer(q.id, optIdx)}
                        className={`w-full rounded-xl border px-3 py-2 text-left text-xs transition ${cls}`}
                      >
                        {opt}
                      </button>
                    );
                  })}
                </div>
                {answered && (
                  <p className="mt-2 rounded-lg bg-[#F4F8FF] p-2 text-[11px] text-slate-600">
                    {q.explanation}
                  </p>
                )}
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
