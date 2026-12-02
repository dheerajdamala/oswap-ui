import type { ModuleActionSpec } from '../types';

export const SSTI_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-template-render',
    label: 'Render Hello Alice',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Template_Render',
    description: 'User supplies plain greeting name `"Alice"` passed as a template data variable.',
    tone: 'cyan',
    sceneSectionId: 'ssti-intro',
  },
  {
    id: 'inject-ssti-expr',
    label: 'Inject {{7*7}} Payload',
    shortLabel: 'Inject {{7*7}}',
    expectedClipName: 'Expression_Payload_Injection',
    description: 'Attacker injects `{{process.env}}` into a dynamically concatenated template string.',
    tone: 'amber',
    sceneSectionId: 'ssti-mechanics',
  },
  {
    id: 'ssti-secrets-leak',
    label: 'Dump Runtime Env',
    shortLabel: 'Leak Env',
    expectedClipName: 'Runtime_Secrets_Leak',
    description: 'Template engine evaluates arbitrary expression inside Code_Eval_Sandbox and leaks env secrets.',
    tone: 'red',
    sceneSectionId: 'ssti-impact',
  },
  {
    id: 'fix-sandboxed-template',
    label: 'Pass Data Not Source',
    shortLabel: 'Fix (Static Tpl)',
    expectedClipName: 'Sandboxed_Engine_Fix',
    description: 'Static template `"Hello {{name}}"` binds user text strictly as inert context data.',
    tone: 'emerald',
    sceneSectionId: 'ssti-prevention',
  },
  {
    id: 'verify-literal-output',
    label: 'Verify Literal Render',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_Literal_Output',
    description: '`{{7*7}}` prints verbatim as literal text without evaluation.',
    tone: 'blue',
    sceneSectionId: 'ssti-prevention',
  },
];
