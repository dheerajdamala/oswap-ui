import type { ModuleActionSpec } from '../types';

export const XSS_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-comment',
    label: 'Normal Comment',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Comment_Post',
    description: 'User submits plain text comment "Great post!"; browser renders harmless text nodes.',
    tone: 'cyan',
    sceneSectionId: 'xss-intro',
  },
  {
    id: 'inject-stored-xss',
    label: 'Store <script> Payload',
    shortLabel: 'Inject XSS',
    expectedClipName: 'Stored_XSS_Injection',
    description: 'Attacker saves <script>fetch(...)</script> inside Web_Forum_Server via unescaped post.',
    tone: 'amber',
    sceneSectionId: 'xss-mechanics',
  },
  {
    id: 'victim-cookie-exfil',
    label: 'Steal Victim Cookie',
    shortLabel: 'Steal Cookie',
    expectedClipName: 'Victim_Browser_Execution',
    description: 'Victim browser executes stored JavaScript and exfiltrates document.cookie.',
    tone: 'red',
    sceneSectionId: 'xss-impact',
  },
  {
    id: 'fix-escape-csp',
    label: 'Enable Escaping + CSP',
    shortLabel: 'Fix (Escape+CSP)',
    expectedClipName: 'Escape_And_CSP_Fix',
    description: 'Context-aware HTML encoding and strict CSP neutralize executable script tags.',
    tone: 'emerald',
    sceneSectionId: 'xss-prevention',
  },
  {
    id: 'verify-xss-safe',
    label: 'Verify Safe Render',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_XSS_Neutralized',
    description: 'Dangerous payload renders strictly as inert literal text (&lt;script&gt;).',
    tone: 'blue',
    sceneSectionId: 'xss-prevention',
  },
];
