export type ActionTone = 'cyan' | 'emerald' | 'amber' | 'red' | 'blue';

export interface CameraPreset {
  id: string;
  label: string;
  position: [number, number, number];
  target: [number, number, number];
  description?: string;
}

export interface SceneObjectMetadata {
  objectName: string;
  displayName: string;
  role: string;
  tier: 'Client' | 'Perimeter' | 'Application' | 'Identity & Policy' | 'Access Gate' | 'Data' | 'Transport';
  accent: ActionTone;
  relevance: string;
  securityNotes: string[];
  cameraOffset?: [number, number, number];
}

export interface ModuleActionSpec {
  id: string;
  label: string;
  shortLabel: string;
  expectedClipName: string;
  description: string;
  tone: ActionTone;
  sceneSectionId: string;
}

export interface TimelineEvent {
  id: string;
  actionId: string;
  timestampSec: number;
  endTimestampSec: number;
  title: string;
  caption: string;
  highlightObjects: string[];
  httpRequest?: {
    method: string;
    endpoint: string;
    actor: string;
    sessionUser: string;
    status: string;
    statusTone: 'ok' | 'warn' | 'danger' | 'blocked';
    headers?: Record<string, string>;
    bodyPreview?: string;
  };
  codeHighlight?: {
    mode: 'vulnerable' | 'fixed';
    lines: [number, number];
    annotation: string;
  };
}

export interface EducationalSection {
  id: string;
  stepNumber: number;
  title: string;
  subtitle: string;
  summary: string;
  keyPoints: Array<{
    heading: string;
    detail: string;
  }>;
  callout?: {
    variant: 'info' | 'warning' | 'security';
    title: string;
    body: string;
  };
  linkedActionId?: string;
}

export interface CodeComparisonBlock {
  title: string;
  language: string;
  vulnerableTitle: string;
  vulnerableCode: string;
  fixedTitle: string;
  fixedCode: string;
}

export interface QuizQuestion {
  id: string;
  prompt: string;
  options: string[];
  correctIndex: number;
  explanation: string;
}

export interface InSceneHotspotSpec {
  id: string;
  objectName: string;
  offset: [number, number, number];
  label: string;
  sublabel?: string;
  tone: ActionTone;
  actionId?: string;
  inspectOnClick?: boolean;
  stepCode?: boolean;
}

export interface CodeExecutionLineSpec {
  lineNumber: number;
  code: string;
  seekSec: number;
  actionId: string;
  highlightObjects: string[];
  variableState: Record<string, string>;
  explanation: string;
}

export interface CodeExecutionPreset {
  id: string;
  label: string;
  mode: 'vulnerable' | 'fixed';
  actionId: string;
  defaultInput: string;
  queryTemplate: string;
  lines: CodeExecutionLineSpec[];
}

export interface ThreeLevelExplanation {
  simpleTitle: string;
  simpleAnalogy: string;
  simpleTakeaway: string;
  technicalSummary: string;
  technicalMechanics: string[];
  developerDetection: string[];
  developerPrevention: string[];
}

export interface VulnerabilityModuleConfig {
  id: string;
  owaspCode: string;
  title: string;
  tagline: string;
  description: string;
  defaultGlbPath: string;
  expectedObjects: SceneObjectMetadata[];
  actions: ModuleActionSpec[];
  timelineEvents: TimelineEvent[];
  educationalSections: EducationalSection[];
  threeLevelGuide?: ThreeLevelExplanation;
  codeComparison: CodeComparisonBlock;
  cameraPresets: CameraPreset[];
  quiz: QuizQuestion[];
  inSceneHotspots?: InSceneHotspotSpec[];
  codeExecutionPresets?: CodeExecutionPreset[];
}
