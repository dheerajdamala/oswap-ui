import type { VulnerabilityModuleConfig } from '../types';
import { CSRF_ACTIONS } from './animationMapping';
import { CSRF_CODE_COMPARISON, CSRF_CODE_PRESETS, CSRF_QUIZ, CSRF_SECTIONS, CSRF_THREE_LEVEL } from './content';
import { CSRF_TIMELINE } from './timeline';

export const csrfModule: VulnerabilityModuleConfig = {
  id: 'csrf',
  owaspCode: 'CSRF-12 · A01',
  title: 'Cross-Site Request Forgery (CSRF)',
  tagline: 'Forged cross-origin requests exploiting ambient browser cookies',
  description:
    'Watch how an innocent visit to an untrusted site auto-submits a bank transfer using your browser’s ambient session cookie—and how Synchronizer CSRF Tokens plus SameSite=Lax block the forgery.',
  defaultGlbPath: '/models/csrf.glb',
  expectedObjects: [
    { objectName: 'Victim_Alice_Browser', displayName: 'Alice’s Browser', role: 'Authenticated User Session', tier: 'Client', accent: 'cyan', relevance: 'Holds active session cookie for bank.app.', securityNotes: [] },
    { objectName: 'Evil_Promo_Site', displayName: 'Evil Promo Site', role: 'Malicious Origin', tier: 'Client', accent: 'red', relevance: 'Hosts hidden auto-submitting form targeting bank.app.', securityNotes: [] },
    { objectName: 'Session_Cookie_Tag', displayName: 'Session Cookie Tag', role: 'Ambient Credential', tier: 'Transport', accent: 'amber', relevance: 'Auto-sent unless SameSite=Lax/Strict is enforced.', securityNotes: [] },
    { objectName: 'Bank_Transfer_API', displayName: 'Bank Transfer API', role: 'State-Changing Endpoint', tier: 'Application', accent: 'blue', relevance: 'Processes transfer POST requests.', securityNotes: [] },
    { objectName: 'Transfer_Authorization_Gate', displayName: 'Authorization Gate', role: 'Request Validator', tier: 'Access Gate', accent: 'amber', relevance: 'Checks session identity vs request intent.', securityNotes: [] },
    { objectName: 'CSRF_Token_Guard', displayName: 'CSRF Token Guard', role: 'Anti-Forgery Control', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Enforces unguessable X-CSRF-Token proof.', securityNotes: [] },
    { objectName: 'Account_Ledger_Vault', displayName: 'Account Ledger Vault', role: 'Financial Balance Store', tier: 'Data', accent: 'cyan', relevance: 'Records debits and balances.', securityNotes: [] },
    { objectName: 'Forged_Form_Request', displayName: 'Forged Form Payload', role: 'Cross-Site POST', tier: 'Transport', accent: 'red', relevance: 'Hidden form submitted from Evil_Promo_Site.', securityNotes: [] },
    { objectName: 'Authorized_Transfer_Slip', displayName: 'Authorized Transfer Slip', role: 'Valid Request', tier: 'Transport', accent: 'cyan', relevance: 'Legitimate transfer carrying valid token.', securityNotes: [] },
  ],
  actions: CSRF_ACTIONS,
  timelineEvents: CSRF_TIMELINE,
  educationalSections: CSRF_SECTIONS,
  threeLevelGuide: CSRF_THREE_LEVEL,
  codeComparison: CSRF_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'csrf-gate', label: 'API & Token Guard', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'ledger', label: 'Ledger Vault', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: CSRF_QUIZ,
  inSceneHotspots: [
    { id: 'hs-csrf-norm', objectName: 'Victim_Alice_Browser', offset: [0, 2.6, 0], label: 'Normal Transfer', tone: 'cyan', actionId: 'normal-transfer' },
    { id: 'hs-csrf-evil', objectName: 'Evil_Promo_Site', offset: [0, 2.6, 0], label: 'Forged Form', tone: 'red', actionId: 'evil-auto-submit' },
    { id: 'hs-csrf-gate', objectName: 'Bank_Transfer_API', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-csrf-fix', objectName: 'CSRF_Token_Guard', offset: [0, 2.5, 0], label: 'Enable CSRF Guard', tone: 'emerald', actionId: 'fix-csrf-token' },
  ],
  codeExecutionPresets: CSRF_CODE_PRESETS,
};
