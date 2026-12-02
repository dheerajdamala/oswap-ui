import type { VulnerabilityModuleConfig } from '../types';
import { SSTI_ACTIONS } from './animationMapping';
import { SSTI_CODE_COMPARISON, SSTI_CODE_PRESETS, SSTI_QUIZ, SSTI_SECTIONS, SSTI_THREE_LEVEL } from './content';
import { SSTI_TIMELINE } from './timeline';

export const sstiModule: VulnerabilityModuleConfig = {
  id: 'ssti',
  owaspCode: 'SSTI-17 · A05',
  title: 'Server-Side Template Injection (SSTI)',
  tagline: 'User input concatenated into template code instead of data context',
  description:
    'See how interpolating `{{7*7}}` or `{{process.env}}` into dynamic template source causes backend code execution, leaks runtime secrets, and disappears when input is bound strictly as template data.',
  defaultGlbPath: '/models/ssti.glb',
  expectedObjects: [
    { objectName: 'Template_Designer', displayName: 'Legitimate User', role: 'Normal Input Sender', tier: 'Client', accent: 'cyan', relevance: 'Submits plain text greeting name.', securityNotes: [] },
    { objectName: 'SSTI_Attacker', displayName: 'SSTI Attacker', role: 'Expression Injector', tier: 'Client', accent: 'red', relevance: 'Injects `{{7*7}}` and prototype escapes.', securityNotes: [] },
    { objectName: 'Web_Template_Router', displayName: 'Template Web Route', role: 'Request Handler', tier: 'Application', accent: 'blue', relevance: 'Routes user string into template compiler.', securityNotes: [] },
    { objectName: 'Template_Render_Engine', displayName: 'Template Compiler', role: 'Render Engine', tier: 'Access Gate', accent: 'amber', relevance: 'Compiles template delimiters and expressions.', securityNotes: [] },
    { objectName: 'Code_Eval_Sandbox', displayName: 'Expression Eval Scope', role: 'Unsafe Eval Context', tier: 'Application', accent: 'amber', relevance: 'Evaluates expressions unless isolated.', securityNotes: [] },
    { objectName: 'Server_Env_Runtime', displayName: 'Server Runtime & Env', role: 'Host Process Secrets', tier: 'Data', accent: 'red', relevance: 'Stores `process.env` secrets & OS handles.', securityNotes: [] },
    { objectName: 'Strict_AutoEscape_Shield', displayName: 'Static Template Guard', role: 'Data-Binding Shield', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Separates fixed template from bound data.', securityNotes: [] },
    { objectName: 'User_Template_Input', displayName: 'Template Input Packet', role: 'User Payload Token', tier: 'Transport', accent: 'cyan', relevance: 'Carries input into template renderer.', securityNotes: [] },
    { objectName: 'Extracted_Secret_Env', displayName: 'Leaked Runtime Secrets', role: 'Exfiltrated Env Token', tier: 'Transport', accent: 'red', relevance: 'Exfiltrated secrets returned in HTTP response.', securityNotes: [] },
  ],
  actions: SSTI_ACTIONS,
  timelineEvents: SSTI_TIMELINE,
  educationalSections: SSTI_SECTIONS,
  threeLevelGuide: SSTI_THREE_LEVEL,
  codeComparison: SSTI_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'engine', label: 'Render & Sandbox', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'runtime', label: 'Runtime Secrets', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: SSTI_QUIZ,
  inSceneHotspots: [
    { id: 'hs-ssti-norm', objectName: 'Template_Designer', offset: [0, 2.6, 0], label: 'Safe Greeting', tone: 'cyan', actionId: 'normal-template-render' },
    { id: 'hs-ssti-atk', objectName: 'SSTI_Attacker', offset: [0, 2.6, 0], label: 'Inject {{7*7}}', tone: 'red', actionId: 'inject-ssti-expr' },
    { id: 'hs-ssti-eng', objectName: 'Template_Render_Engine', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-ssti-fix', objectName: 'Strict_AutoEscape_Shield', offset: [0, 2.5, 0], label: 'Bind Data Only', tone: 'emerald', actionId: 'fix-sandboxed-template' },
  ],
  codeExecutionPresets: SSTI_CODE_PRESETS,
};
