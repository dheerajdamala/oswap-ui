import type { VulnerabilityModuleConfig } from '../types';
import { IDOR_ACTIONS } from './animationMapping';
import { IDOR_CODE_COMPARISON, IDOR_CODE_PRESETS, IDOR_QUIZ, IDOR_SECTIONS, IDOR_THREE_LEVEL } from './content';
import { IDOR_TIMELINE } from './timeline';

export const idorModule: VulnerabilityModuleConfig = {
  id: 'idor',
  owaspCode: 'IDOR-16 · A01',
  title: 'Insecure Direct Object Reference (IDOR)',
  tagline: 'Tampering with object IDs to access another user’s records',
  description:
    'Explore horizontal privilege escalation in 3D as an authenticated user swaps invoice ID `1001` for `1002`, pulls another customer’s invoice, and gets blocked by query-scoped ownership ACLs.',
  defaultGlbPath: '/models/idor.glb',
  expectedObjects: [
    { objectName: 'User_Alice_Invoice', displayName: 'Alice (Owner 1001)', role: 'Authenticated User A', tier: 'Client', accent: 'cyan', relevance: 'Authorized owner of Invoice 1001.', securityNotes: [] },
    { objectName: 'User_Bob_Victim', displayName: 'Bob (Owner 1002)', role: 'Victim Tenant B', tier: 'Client', accent: 'red', relevance: 'Victim whose Invoice 1002 is targeted.', securityNotes: [] },
    { objectName: 'Web_Invoice_Portal', displayName: 'Invoice API Portal', role: 'REST Endpoint', tier: 'Application', accent: 'blue', relevance: 'Exposes `/api/invoices/:id`.', securityNotes: [] },
    { objectName: 'UUID_Lookup_Engine', displayName: 'Object Lookup Engine', role: 'DB Query Builder', tier: 'Access Gate', accent: 'amber', relevance: 'Resolves requested invoice ID.', securityNotes: [] },
    { objectName: 'Ownership_ACL_Verifier', displayName: 'Ownership ACL Guard', role: 'Object Auth Control', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Enforces `owner_id == req.user.id`.', securityNotes: [] },
    { objectName: 'Invoice_Archive_Vault', displayName: 'Invoice Archive Vault', role: 'Tenant Database', tier: 'Data', accent: 'cyan', relevance: 'Stores multi-tenant invoice records.', securityNotes: [] },
    { objectName: 'Invoice_1001_Alice', displayName: 'Invoice #1001 (Alice)', role: 'Alice’s Record', tier: 'Data', accent: 'cyan', relevance: 'Authorized document for Alice.', securityNotes: [] },
    { objectName: 'Invoice_1002_Bob', displayName: 'Invoice #1002 (Bob)', role: 'Bob’s Private Record', tier: 'Data', accent: 'red', relevance: 'Private record leaked without ACL check.', securityNotes: [] },
    { objectName: 'IDOR_Request_Badge', displayName: 'ID Parameter Request', role: 'Animated API Token', tier: 'Transport', accent: 'amber', relevance: 'Carries tampered ID parameter.', securityNotes: [] },
  ],
  actions: IDOR_ACTIONS,
  timelineEvents: IDOR_TIMELINE,
  educationalSections: IDOR_SECTIONS,
  threeLevelGuide: IDOR_THREE_LEVEL,
  codeComparison: IDOR_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'acl-gate', label: 'Lookup & ACL Guard', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'vault', label: 'Invoice Vault', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: IDOR_QUIZ,
  inSceneHotspots: [
    { id: 'hs-idor-norm', objectName: 'User_Alice_Invoice', offset: [0, 2.6, 0], label: 'Fetch 1001', tone: 'cyan', actionId: 'normal-invoice-lookup' },
    { id: 'hs-idor-atk', objectName: 'User_Bob_Victim', offset: [0, 2.6, 0], label: 'Tamper -> 1002', tone: 'red', actionId: 'numeric-id-tamper' },
    { id: 'hs-idor-lkp', objectName: 'UUID_Lookup_Engine', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-idor-fix', objectName: 'Ownership_ACL_Verifier', offset: [0, 2.5, 0], label: 'Owner ACL', tone: 'emerald', actionId: 'fix-ownership-acl' },
  ],
  codeExecutionPresets: IDOR_CODE_PRESETS,
};
