import type { TimelineEvent } from '../types';

/**
 * Synchronized timeline events mapped to seconds within each 7.5s (180f @ 24fps) Blender clip.
 * Drives captions, highlighted 3D objects, HTTP telemetry, and code-line focus.
 */
export const BROKEN_ACCESS_CONTROL_TIMELINE: TimelineEvent[] = [
  // ── Clip 1: Normal_Authorized_Access (0.0s – 7.5s) ───────────────────────
  {
    id: 'normal-1',
    actionId: 'normal-access',
    timestampSec: 0.0,
    endTimestampSec: 1.6,
    title: 'Alice Initiates Profile Request',
    caption:
      'Alice sends a legitimate authenticated request to GET /api/users/101/profile through the perimeter firewall.',
    highlightObjects: ['User_Alice', 'Firewall', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101 (role: user)',
      status: 'IN TRANSIT',
      statusTone: 'ok',
      headers: { Authorization: 'Bearer eyJ...alice_101' },
    },
  },
  {
    id: 'normal-2',
    actionId: 'normal-access',
    timestampSec: 1.6,
    endTimestampSec: 3.3,
    title: 'Authentication (AuthN) Verifies Identity',
    caption:
      'Web_Server delegates token verification to Authentication_Server: "Who are you?" -> Confirmed as Alice (ID 101).',
    highlightObjects: ['Web_Server', 'Authentication_Server'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101 (verified)',
      status: 'AuthN OK',
      statusTone: 'ok',
    },
  },
  {
    id: 'normal-3',
    actionId: 'normal-access',
    timestampSec: 3.3,
    endTimestampSec: 4.9,
    title: 'Authorization (AuthZ) Evaluates Ownership',
    caption:
      'Authorization_Server answers "What can you access?": requested ID 101 matches authenticated user 101.',
    highlightObjects: ['Authorization_Server', 'Security_Gate'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101 === target=101',
      status: 'AuthZ ALLOW',
      statusTone: 'ok',
    },
  },
  {
    id: 'normal-4',
    actionId: 'normal-access',
    timestampSec: 4.9,
    endTimestampSec: 7.5,
    title: 'Authorized Profile Data Returned',
    caption:
      'Security_Gate opens cleanly. Database_Server retrieves Vault 101 and returns Alice’s own profile (HTTP 200 OK).',
    highlightObjects: ['Security_Gate', 'Database_Server', 'User_Alice'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101',
      status: '200 OK',
      statusTone: 'ok',
      bodyPreview: '{ "id": 101, "name": "Alice Mercer", "tier": "standard" }',
    },
  },

  // ── Clip 2: Unauthorized_Access_Attempt (0.0s – 7.5s) ────────────────────
  {
    id: 'attack-1',
    actionId: 'launch-attack',
    timestampSec: 0.0,
    endTimestampSec: 1.5,
    title: 'Attacker Holds a Valid Session',
    caption:
      'The attacker logs in as an ordinary user (ID 101) and captures their own baseline API request.',
    highlightObjects: ['Attacker', 'Firewall', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101 (valid JWT)',
      status: 'CAPTURED',
      statusTone: 'warn',
      headers: { Authorization: 'Bearer eyJ...attacker_101' },
    },
  },
  {
    id: 'attack-2',
    actionId: 'launch-attack',
    timestampSec: 1.5,
    endTimestampSec: 3.1,
    title: 'IDOR Parameter Tampering (/101 → /102)',
    caption:
      'Attacker modifies the resource identifier from /api/users/101/profile to /api/users/102/profile (Bob’s ID). Firewall permits valid HTTP syntax.',
    highlightObjects: ['Data_Packet', 'Web_Server'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101 → target=102',
      status: 'ID TAMPERED',
      statusTone: 'warn',
    },
    codeHighlight: {
      mode: 'vulnerable',
      lines: [1, 4],
      annotation: 'req.params.id is attacker-controlled ("102").',
    },
  },
  {
    id: 'attack-3',
    actionId: 'launch-attack',
    timestampSec: 3.1,
    endTimestampSec: 4.8,
    title: 'Authentication Succeeds — Not Enough!',
    caption:
      'Authentication_Server validates the attacker’s JWT signature. AuthN only proves identity, NOT permission to view Bob’s record.',
    highlightObjects: ['Authentication_Server', 'Web_Server'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101 (AuthN VALID)',
      status: 'AuthN PASSES',
      statusTone: 'warn',
    },
    codeHighlight: {
      mode: 'vulnerable',
      lines: [2, 3],
      annotation: 'requireAuth() checks login only — no ownership check!',
    },
  },
  {
    id: 'attack-4',
    actionId: 'launch-attack',
    timestampSec: 4.8,
    endTimestampSec: 7.5,
    title: 'Missing Object-Level Authorization Check',
    caption:
      'Authorization_Server lacks an ownership check (session.userId === 102). Security_Gate erroneously opens for the tampered request.',
    highlightObjects: ['Authorization_Server', 'Security_Gate'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101 ≠ owner=102',
      status: 'BYPASSED',
      statusTone: 'danger',
    },
    codeHighlight: {
      mode: 'vulnerable',
      lines: [4, 7],
      annotation: 'Direct DB query runs without verifying req.user.id === targetId.',
    },
  },

  // ── Clip 3: Data_Exposure (0.0s – 7.5s) ──────────────────────────────────
  {
    id: 'impact-1',
    actionId: 'show-impact',
    timestampSec: 0.0,
    endTimestampSec: 2.2,
    title: 'Database Receives Unchecked Query',
    caption:
      'Database_Server executes SELECT * FROM profiles WHERE id = 102 because the application tier trusted the client-supplied ID.',
    highlightObjects: ['Database_Server', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101',
      status: 'QUERYING #102',
      statusTone: 'danger',
    },
  },
  {
    id: 'impact-2',
    actionId: 'show-impact',
    timestampSec: 2.2,
    endTimestampSec: 5.0,
    title: 'Bob’s Protected Record Exfiltrated',
    caption:
      'Vault 102 opens and Bob’s private profile payload travels back across the open gate, web tier, and firewall to the attacker.',
    highlightObjects: ['Database_Server', 'Security_Gate', 'Web_Server', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101',
      status: '200 OK (LEAKED)',
      statusTone: 'danger',
      bodyPreview: '{ "id": 102, "name": "Bob Vance", "ssnLast4": "8419", "role": "finance" }',
    },
  },
  {
    id: 'impact-3',
    actionId: 'show-impact',
    timestampSec: 5.0,
    endTimestampSec: 7.5,
    title: 'Confidentiality Breach Detected',
    caption:
      'Unauthorized data exposure complete. Without object-level access control, an attacker can enumerate IDs 100..N across every user.',
    highlightObjects: ['Attacker', 'User_Bob'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101',
      status: 'BREACH CONFIRMED',
      statusTone: 'danger',
    },
  },

  // ── Clip 4: Access_Control_Fix (0.0s – 7.5s) ─────────────────────────────
  {
    id: 'fix-1',
    actionId: 'fix-vulnerability',
    timestampSec: 0.0,
    endTimestampSec: 2.0,
    title: 'Server-Side Ownership Policy Deployed',
    caption:
      'Authorization_Server enforces deny-by-default object-level authorization: only the resource owner or an explicit admin role may read profile #102.',
    highlightObjects: ['Authorization_Server', 'Security_Gate'],
    httpRequest: {
      method: 'POLICY',
      endpoint: 'enforceOwnership(req.user.id, targetId)',
      actor: 'Policy Engine',
      sessionUser: 'Deny-by-Default Active',
      status: 'HARDENED',
      statusTone: 'ok',
    },
    codeHighlight: {
      mode: 'fixed',
      lines: [1, 5],
      annotation: 'Server binds authorization decision to trusted session sub.',
    },
  },
  {
    id: 'fix-2',
    actionId: 'fix-vulnerability',
    timestampSec: 2.0,
    endTimestampSec: 4.5,
    title: 'Attacker Replays Tampered /102 Request',
    caption:
      'Attacker sends the same /api/users/102/profile request with their valid Session #101 token. AuthN passes, then AuthZ evaluates ownership.',
    highlightObjects: ['Attacker', 'Web_Server', 'Authentication_Server', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101 ≠ owner=102',
      status: 'CHECKING AUTHZ',
      statusTone: 'warn',
    },
  },
  {
    id: 'fix-3',
    actionId: 'fix-vulnerability',
    timestampSec: 4.5,
    endTimestampSec: 7.5,
    title: 'HTTP 403 Forbidden — Data Protected',
    caption:
      'Authorization_Server rejects the request (101 !== 102). Security_Gate deploys the 403 barrier, packet bounces back, and Database_Server stays untouched.',
    highlightObjects: ['Authorization_Server', 'Security_Gate', 'Database_Server'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/102/profile',
      actor: 'Attacker (Session #101)',
      sessionUser: 'sub=101',
      status: '403 FORBIDDEN',
      statusTone: 'blocked',
      bodyPreview: '{ "error": "Forbidden", "message": "Access to user 102 denied" }',
    },
    codeHighlight: {
      mode: 'fixed',
      lines: [4, 7],
      annotation: 'Returns HTTP 403 Forbidden and logs security audit event.',
    },
  },

  // ── Clip 5: Secure_Access (0.0s – 7.5s) ──────────────────────────────────
  {
    id: 'secure-1',
    actionId: 'test-secure-access',
    timestampSec: 0.0,
    endTimestampSec: 2.4,
    title: 'Legitimate Post-Fix Request',
    caption:
      'Alice requests /api/users/101/profile after the security patch to confirm authorized functionality remains intact.',
    highlightObjects: ['User_Alice', 'Firewall', 'Web_Server', 'Data_Packet'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101',
      status: 'IN TRANSIT',
      statusTone: 'ok',
    },
  },
  {
    id: 'secure-2',
    actionId: 'test-secure-access',
    timestampSec: 2.4,
    endTimestampSec: 4.8,
    title: 'AuthN + Ownership Verification Pass',
    caption:
      'Authentication confirms Alice (101), and the hardened Authorization_Server validates req.user.id (101) === targetId (101).',
    highlightObjects: ['Authentication_Server', 'Authorization_Server'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101 === owner=101',
      status: 'AUTHZ VERIFIED',
      statusTone: 'ok',
    },
  },
  {
    id: 'secure-3',
    actionId: 'test-secure-access',
    timestampSec: 4.8,
    endTimestampSec: 7.5,
    title: 'Secure Access Completed (200 OK)',
    caption:
      'Security_Gate opens exclusively for Alice’s validated request, delivers Vault 101, and seals again immediately.',
    highlightObjects: ['Security_Gate', 'Database_Server', 'User_Alice'],
    httpRequest: {
      method: 'GET',
      endpoint: '/api/users/101/profile',
      actor: 'Alice (User #101)',
      sessionUser: 'sub=101',
      status: '200 OK',
      statusTone: 'ok',
      bodyPreview: '{ "id": 101, "name": "Alice Mercer", "status": "verified" }',
    },
  },
];
