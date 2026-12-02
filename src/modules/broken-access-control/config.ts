import type { VulnerabilityModuleConfig } from '../types';
import { BROKEN_ACCESS_CONTROL_ACTIONS } from './animationMapping';
import {
  BROKEN_ACCESS_CONTROL_CODE,
  BROKEN_ACCESS_CONTROL_QUIZ,
  BROKEN_ACCESS_CONTROL_SECTIONS,
  BROKEN_ACCESS_CONTROL_THREE_LEVEL,
} from './content';
import { BROKEN_ACCESS_CONTROL_TIMELINE } from './timeline';

export const brokenAccessControlModule: VulnerabilityModuleConfig = {
  id: 'broken-access-control',
  owaspCode: 'A01:2025',
  title: 'Broken Access Control',
  tagline: 'Users acting outside their intended permissions',
  description:
    'Explore how missing server-side object ownership checks allow an authenticated attacker to tamper with /api/users/101/profile to /api/users/102/profile, extract Bob’s private data, and how deny-by-default authorization stops the attack with HTTP 403 Forbidden.',
  defaultGlbPath: '/models/broken-access-control.glb',
  expectedObjects: [
    {
      objectName: 'User_Alice',
      displayName: 'Alice (Legitimate User #101)',
      role: 'Authenticated Standard User',
      tier: 'Client',
      accent: 'cyan',
      relevance:
        'Represents a legitimate user requesting only her own profile (/api/users/101/profile). Used to verify both normal access and post-fix regression safety.',
      securityNotes: [
        'Holds valid JWT / session for User ID 101.',
        'Should always receive HTTP 200 OK for her own resources.',
      ],
      cameraOffset: [0, 3.8, 5.2],
    },
    {
      objectName: 'User_Bob',
      displayName: 'Bob (Protected Victim #102)',
      role: 'Protected Resource Owner',
      tier: 'Client',
      accent: 'blue',
      relevance:
        'Another user on the same application whose private profile (#102) must be isolated from all other non-admin users.',
      securityNotes: [
        'Owns Vault_102_Bob in Database_Server.',
        'Any access to ID 102 by User #101 violates object-level authorization.',
      ],
      cameraOffset: [0, 3.8, 5.2],
    },
    {
      objectName: 'Attacker',
      displayName: 'Attacker (Malicious User)',
      role: 'Authenticated Adversary',
      tier: 'Client',
      accent: 'red',
      relevance:
        'Logs in with a legitimate account and tampers the API identifier from 101 to 102 to test for Broken Access Control (IDOR).',
      securityNotes: [
        'Already holds a valid Authentication token — proving AuthN alone cannot stop insider or lateral attacks.',
        'Enumerates sequential IDs if server-side ownership checks are missing.',
      ],
      cameraOffset: [0, 3.8, 5.2],
    },
    {
      objectName: 'Firewall',
      displayName: 'Perimeter Firewall',
      role: 'Network & HTTP Boundary Filter',
      tier: 'Perimeter',
      accent: 'cyan',
      relevance:
        'Inspects network traffic and TLS/HTTP structure, but cannot determine whether a valid authenticated user owns record #102.',
      securityNotes: [
        'Demonstrates why network perimeter controls do not replace application-layer authorization.',
      ],
      cameraOffset: [0, 4.2, 6.2],
    },
    {
      objectName: 'Web_Server',
      displayName: 'Web Application Server',
      role: 'API Router & Request Orchestrator',
      tier: 'Application',
      accent: 'blue',
      relevance:
        'Receives /api/users/:id/profile, extracts the untrusted :id parameter, and orchestrates AuthN, AuthZ, and database queries.',
      securityNotes: [
        'Must never trust client-supplied user IDs without server-side policy verification.',
      ],
      cameraOffset: [0, 4.0, 5.6],
    },
    {
      objectName: 'Authentication_Server',
      displayName: 'Authentication Server (AuthN)',
      role: 'Identity Verification Service',
      tier: 'Identity & Policy',
      accent: 'cyan',
      relevance:
        'Answers "Who are you?" by validating credentials and tokens. Passes for both Alice and the logged-in Attacker.',
      securityNotes: [
        'Verifies token integrity and extracts trusted subject claim (sub=101).',
        'Does NOT decide whether sub=101 can access target=102.',
      ],
      cameraOffset: [-1.2, 4.0, 5.6],
    },
    {
      objectName: 'Authorization_Server',
      displayName: 'Authorization System (AuthZ)',
      role: 'Policy & Ownership Decision Engine',
      tier: 'Identity & Policy',
      accent: 'amber',
      relevance:
        'Answers "What are you allowed to access?" This is the exact control that fails when object-level checks are omitted and succeeds when enforced.',
      securityNotes: [
        'Compares trusted req.user.id against resource.ownerId.',
        'Applies RBAC, ABAC, and deny-by-default rules.',
      ],
      cameraOffset: [1.2, 4.0, 5.6],
    },
    {
      objectName: 'Security_Gate',
      displayName: 'Access-Control Security Gate',
      role: 'Policy Enforcement Point (PEP)',
      tier: 'Access Gate',
      accent: 'emerald',
      relevance:
        'Enforces the Authorization_Server decision before traffic reaches Database_Server — opening on allow or raising HTTP 403 Forbidden on deny.',
      securityNotes: [
        'Acts as the physical metaphor for server-side middleware guarding the data layer.',
      ],
      cameraOffset: [0, 4.0, 5.4],
    },
    {
      objectName: 'Database_Server',
      displayName: 'Database Server & Data Vaults',
      role: 'Protected Persistence Layer',
      tier: 'Data',
      accent: 'cyan',
      relevance:
        'Stores isolated user vaults (ID 101 for Alice, ID 102 for Bob). Executes whatever query the application tier allows.',
      securityNotes: [
        'Without upstream AuthZ or Row-Level Security, returns Bob’s record #102 to the attacker.',
      ],
      cameraOffset: [0, 4.4, 6.2],
    },
    {
      objectName: 'Data_Packet',
      displayName: 'API Request / Response Packet',
      role: 'Animated Network Payload',
      tier: 'Transport',
      accent: 'cyan',
      relevance:
        'Carries the API route (/users/101 vs /users/102) and returned profile payload across every architectural tier.',
      securityNotes: [
        'Watch the floating route badge swap from /users/101 to /users/102 during the IDOR demonstration.',
      ],
      cameraOffset: [0, 3.6, 5.0],
    },
  ],
  actions: BROKEN_ACCESS_CONTROL_ACTIONS,
  timelineEvents: BROKEN_ACCESS_CONTROL_TIMELINE,
  educationalSections: BROKEN_ACCESS_CONTROL_SECTIONS,
  threeLevelGuide: BROKEN_ACCESS_CONTROL_THREE_LEVEL,
  codeComparison: BROKEN_ACCESS_CONTROL_CODE,
  cameraPresets: [
    {
      id: 'overview',
      label: 'Full Architecture',
      position: [0, 10.8, 17.8],
      target: [0, 1.1, 0.2],
      description: 'Cinematic front overview across all tiers',
    },
    {
      id: 'clients',
      label: 'Client Tier',
      position: [0, 5.8, 13.5],
      target: [0, 1.0, 6.6],
      description: 'Alice, Bob, and Attacker workstations',
    },
    {
      id: 'identity-policy',
      label: 'AuthN vs AuthZ',
      position: [0, 6.4, 7.6],
      target: [0, 1.4, -0.3],
      description: 'Web Server flanked by Authentication and Authorization servers',
    },
    {
      id: 'gate-vault',
      label: 'Gate & Database',
      position: [3.8, 5.5, 2.8],
      target: [0, 1.3, -5.0],
      description: 'Security Gate guarding User 101 and User 102 vaults',
    },
  ],
  quiz: BROKEN_ACCESS_CONTROL_QUIZ,
  inSceneHotspots: [
    {
      id: 'bac-hs-alice',
      objectName: 'User_Alice',
      offset: [0, 2.5, 0],
      label: 'Normal Access',
      tone: 'cyan',
      actionId: 'normal-access',
    },
    {
      id: 'bac-hs-attacker',
      objectName: 'Attacker',
      offset: [0, 2.5, 0],
      label: 'Launch IDOR',
      tone: 'amber',
      actionId: 'launch-attack',
    },
    {
      id: 'bac-hs-authz',
      objectName: 'Authorization_Server',
      offset: [0, 2.6, 0],
      label: 'Fix AuthZ',
      tone: 'emerald',
      actionId: 'fix-vulnerability',
    },
    {
      id: 'bac-hs-gate',
      objectName: 'Security_Gate',
      offset: [0, 2.8, 0],
      label: 'Step Code',
      tone: 'blue',
      stepCode: true,
    },
    {
      id: 'bac-hs-db',
      objectName: 'Database_Server',
      offset: [0, 3.0, 0],
      label: 'Show Leak',
      tone: 'red',
      actionId: 'show-impact',
    },
  ],
  codeExecutionPresets: [
    {
      id: 'bac-idor',
      label: 'Vulnerable: Missing Ownership Check',
      mode: 'vulnerable',
      actionId: 'launch-attack',
      defaultInput: '102',
      queryTemplate: 'GET /api/users/{{INPUT}}/profile (Session sub=101)',
      lines: [
        {
          lineNumber: 1,
          code: "app.get('/api/users/:id/profile', requireAuth, async (req, res) => {",
          seekSec: 0.8,
          actionId: 'launch-attack',
          highlightObjects: ['Attacker', 'Firewall', 'Data_Packet'],
          variableState: { sessionSub: '101', endpoint: '/api/users/102/profile' },
          explanation: 'Attacker sends valid session (101) with tampered path ID (102).',
        },
        {
          lineNumber: 2,
          code: '  const targetUserId = Number(req.params.id); // 102 (Bob)',
          seekSec: 2.3,
          actionId: 'launch-attack',
          highlightObjects: ['Web_Server', 'Data_Packet'],
          variableState: { targetUserId: '102', authNVerified: 'true (sub=101)' },
          explanation: 'Web_Server extracts targetUserId=102; AuthN passes because session is valid.',
        },
        {
          lineNumber: 3,
          code: '  // MISSING: if (req.user.id !== targetUserId) return 403;',
          seekSec: 5.5,
          actionId: 'launch-attack',
          highlightObjects: ['Authorization_Server', 'Security_Gate'],
          variableState: { ownershipCheck: 'SKIPPED', securityGate: 'OPENED' },
          explanation: 'Authorization_Server skips ownership verification and opens Security_Gate.',
        },
        {
          lineNumber: 4,
          code: '  const profile = await db.profiles.findUnique({ where: { userId: targetUserId } });',
          seekSec: 2.4,
          actionId: 'show-impact',
          highlightObjects: ['Database_Server'],
          variableState: { leakedRecord: 'Bob (#102)', httpStatus: '200 OK (EXPOSED)' },
          explanation: 'Database returns Bob’s protected profile directly to the attacker.',
        },
      ],
    },
    {
      id: 'bac-fixed',
      label: 'Fixed: Server-Side Ownership Check',
      mode: 'fixed',
      actionId: 'fix-vulnerability',
      defaultInput: '102',
      queryTemplate: 'GET /api/users/{{INPUT}}/profile (Session sub=101)',
      lines: [
        {
          lineNumber: 1,
          code: 'const targetUserId = Number(req.params.id); // 102',
          seekSec: 2.4,
          actionId: 'fix-vulnerability',
          highlightObjects: ['Attacker', 'Web_Server', 'Authentication_Server'],
          variableState: { sessionSub: '101', targetUserId: '102' },
          explanation: 'AuthN confirms caller is sub=101 requesting target=102.',
        },
        {
          lineNumber: 2,
          code: 'if (req.user.id !== targetUserId && !req.user.isAdmin) {',
          seekSec: 4.9,
          actionId: 'fix-vulnerability',
          highlightObjects: ['Authorization_Server'],
          variableState: { isOwner: 'false (101 !== 102)', policyVerdict: 'DENY' },
          explanation: 'Authorization_Server detects ownership mismatch.',
        },
        {
          lineNumber: 3,
          code: "  return res.status(403).json({ error: 'Forbidden' });",
          seekSec: 6.2,
          actionId: 'fix-vulnerability',
          highlightObjects: ['Security_Gate', 'Database_Server'],
          variableState: { httpStatus: '403 FORBIDDEN', databaseTouched: 'false' },
          explanation: 'Security_Gate raises the HTTP 403 barrier; Bob’s vault stays untouched.',
        },
      ],
    },
  ],
};
