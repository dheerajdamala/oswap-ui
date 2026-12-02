import type { CodeComparisonBlock, EducationalSection, QuizQuestion, ThreeLevelExplanation } from '../types';

export const BROKEN_ACCESS_CONTROL_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'The House Gate Without a Name Check',
  simpleAnalogy:
    'Imagine your neighborhood has a security gate. It checks if you live in the neighborhood (Authentication), and then lets you walk into ANY house you point to—even your neighbor Bob’s house—because nobody checked whose name is on the mailbox!',
  simpleTakeaway:
    'Knowing who someone is (Authentication) is not the same as checking what they are allowed to open (Authorization).',
  technicalSummary:
    'Broken Access Control occurs when a backend endpoint authenticates a caller via session or JWT, but relies on a client-supplied identifier (`/api/users/:id/profile`) without verifying object ownership or role permissions server-side.',
  technicalMechanics: [
    'Attacker authenticates normally as User 101 and intercepts their own API call.',
    'Attacker changes `101` to `102` (IDOR — a manifestation of Broken Access Control).',
    'Server checks `requireAuth` (passes) but omits `req.user.id === targetId`, leaking Bob’s record.',
  ],
  developerDetection: [
    'Review every route taking `:id` or query resource keys for central authorization middleware.',
    'Write automated negative integration tests verifying User A receives `403` when requesting User B’s ID.',
  ],
  developerPrevention: [
    'Enforce object-level ownership (`req.user.id === resource.ownerId`) and RBAC/ABAC server-side.',
    'Adopt deny-by-default policies and derive user identity strictly from verified session/JWT claims.',
  ],
};

export const BROKEN_ACCESS_CONTROL_SECTIONS: EducationalSection[] = [
  {
    id: 'authn-vs-authz',
    stepNumber: 1,
    title: 'Authentication vs. Authorization',
    subtitle: 'Two distinct security layers that are frequently confused',
    summary:
      'Broken Access Control often happens when a developer checks that a user is logged in (Authentication) and mistakenly assumes that is enough to grant access to any requested record (Authorization).',
    keyPoints: [
      {
        heading: 'Authentication (AuthN) — "Who are you?"',
        detail:
          'Verifies the caller’s identity via credentials, session cookies, or signed JWTs. In our 3D scene, Authentication_Server confirms Alice is User #101 and the attacker is also a validly logged-in user.',
      },
      {
        heading: 'Authorization (AuthZ) — "What are you allowed to access?"',
        detail:
          'Evaluates permissions, roles, and resource ownership after identity is established. Authorization_Server must verify whether User #101 is permitted to read or mutate Profile #102.',
      },
    ],
    callout: {
      variant: 'info',
      title: 'Key Mental Model',
      body: 'A valid boarding pass proves who you are at airport security (AuthN), but your seat assignment (AuthZ) dictates which specific seat you may occupy.',
    },
    linkedActionId: 'normal-access',
  },
  {
    id: 'broken-access-control',
    stepNumber: 2,
    title: 'Broken Access Control (OWASP A01:2025)',
    subtitle: 'Missing or bypassed server-side policy enforcement',
    summary:
      'Access control enforces policy such that users cannot act outside of their intended permissions. Failures occur when enforcement is missing, only checked in the UI/frontend, or not tied to trusted server-side session state.',
    keyPoints: [
      {
        heading: 'Why Perimeter Firewalls Don’t Stop It',
        detail:
          'A network firewall or WAF sees a syntactically valid HTTPS GET request with a valid session header. Only the application’s server-side authorization layer knows that User #101 does not own Profile #102.',
      },
      {
        heading: 'Client-Side Checks Are Easily Bypassed',
        detail:
          'Hiding an "Edit" button in React or obfuscating IDs in the browser provides zero security. Attackers replay and tamper API requests directly with curl, scripts, or intercepting proxies.',
      },
    ],
    linkedActionId: 'launch-attack',
  },
  {
    id: 'idor-demo',
    stepNumber: 3,
    title: 'IDOR Demonstration (/101 → /102)',
    subtitle: 'Insecure Direct Object Reference in action',
    summary:
      'In this demonstration, the API exposes a predictable direct object reference: /api/users/101/profile. By changing 101 to 102, the attacker targets Bob’s protected profile while using their own valid session token.',
    keyPoints: [
      {
        heading: 'Identifier Manipulation',
        detail:
          'Any user-supplied identifier (URL path parameter, query string, JSON body field, or hidden form input) must be treated as untrusted input.',
      },
      {
        heading: 'OWASP Taxonomy Clarification',
        detail:
          'IDOR (Insecure Direct Object Reference) is one specific manifestation of Broken Access Control — it is NOT a separate official OWASP Top 10 category.',
      },
    ],
    callout: {
      variant: 'warning',
      title: 'Why IDOR Is Not Its Own OWASP Category',
      body: 'Starting in OWASP Top 10 2017 and continuing through A01:2025, IDOR and Missing Function Level Access Control were unified under Broken Access Control.',
    },
    linkedActionId: 'launch-attack',
  },
  {
    id: 'impact',
    stepNumber: 4,
    title: 'Security & Business Impact',
    subtitle: 'What happens when unauthorized requests reach the database',
    summary:
      'When Security_Gate opens without an ownership check, the database fulfills the query and leaks Bob’s private record. In real systems, attackers automate enumeration across millions of IDs.',
    keyPoints: [
      {
        heading: 'Unauthorized Data Exposure (Confidentiality)',
        detail:
          'PII, financial records, medical data, or private documents belonging to other tenants or users can be scraped in bulk.',
      },
      {
        heading: 'Unauthorized Modifications & Integrity Loss',
        detail:
          'If the same pattern affects PUT/PATCH/DELETE endpoints, attackers can overwrite another user’s email, reset passwords, or tamper with records.',
      },
      {
        heading: 'Privilege Escalation & Administrative Access',
        detail:
          'Missing function-level or role checks can allow regular users to invoke /api/admin/* endpoints or elevate their own role claim.',
      },
    ],
    linkedActionId: 'show-impact',
  },
  {
    id: 'prevention',
    stepNumber: 5,
    title: 'Prevention & Defence in Depth',
    subtitle: 'How to fix Broken Access Control reliably',
    summary:
      'Effective access control centralizes policy evaluation on the server, defaults to deny, and verifies both role capability and object ownership on every request.',
    keyPoints: [
      {
        heading: 'Server-Side & Object-Level Authorization (BOLA/IDOR Fix)',
        detail:
          'Derive the caller’s identity exclusively from the verified server session or JWT (req.user.id), then compare it against the target resource’s ownerId before returning or mutating data.',
      },
      {
        heading: 'RBAC & ABAC',
        detail:
          'Use Role-Based Access Control (RBAC) for coarse capabilities (admin vs user) and Attribute-Based Access Control (ABAC) for fine-grained rules (ownerId, tenantId, department).',
      },
      {
        heading: 'Deny-by-Default & Least Privilege',
        detail:
          'Reject all requests unless an explicit policy rule allows them. Grant users and service accounts the minimum privileges required.',
      },
      {
        heading: 'Secure Session Management & Audit Logging',
        detail:
          'Invalidate tokens on logout, use short-lived signed tokens, return HTTP 403 Forbidden (or 404 to prevent enumeration), and log denied authorization attempts.',
      },
    ],
    callout: {
      variant: 'security',
      title: 'Best Practice',
      body: 'Prefer deriving the current user directly from the session (e.g. /api/me/profile) when possible, and enforce central authorization middleware on all parameterized routes.',
    },
    linkedActionId: 'fix-vulnerability',
  },
];

export const BROKEN_ACCESS_CONTROL_CODE: CodeComparisonBlock = {
  title: 'Express / TypeScript API Route Comparison',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: AuthN Only (Missing Object-Level AuthZ)',
  vulnerableCode: `app.get('/api/users/:id/profile', requireAuth, async (req, res) => {
  // AuthN passed (req.user is valid), BUT req.params.id is untrusted!
  const targetUserId = Number(req.params.id);

  // BROKEN: Queries any user ID without checking ownership or role
  const profile = await db.profiles.findUnique({ where: { userId: targetUserId } });
  return res.status(200).json(profile);
});`,
  fixedTitle: 'Fixed: Server-Side Object Ownership + RBAC + Deny-by-Default',
  fixedCode: `app.get('/api/users/:id/profile', requireAuth, async (req, res) => {
  const targetUserId = Number(req.params.id);
  const isOwner = req.user.id === targetUserId;
  const isAdmin = req.user.roles.includes('SECURITY_ADMIN');

  if (!isOwner && !isAdmin) {
    auditLog.warn('AuthZ denied', { actor: req.user.id, target: targetUserId });
    return res.status(403).json({ error: 'Forbidden' });
  }
  const profile = await db.profiles.findUnique({ where: { userId: targetUserId } });
  return res.status(200).json(profile);
});`,
};

export const BROKEN_ACCESS_CONTROL_QUIZ: QuizQuestion[] = [
  {
    id: 'q1',
    prompt:
      'An attacker logs in with their own valid account (ID 101) and requests GET /api/users/102/profile, receiving Bob’s data. Which security control failed?',
    options: [
      'Authentication (AuthN), because the attacker’s password was weak',
      'Authorization (AuthZ), because the server did not verify resource ownership for ID 102',
      'TLS transport encryption, because the URL path was visible in the browser',
      'Perimeter Firewall rules, because HTTP GET requests were not blocked',
    ],
    correctIndex: 1,
    explanation:
      'Authentication succeeded because the attacker had a valid session (ID 101). Authorization failed because the server never verified whether user 101 was allowed to access resource 102.',
  },
  {
    id: 'q2',
    prompt: 'How does IDOR relate to OWASP A01:2025 — Broken Access Control?',
    options: [
      'IDOR is an outdated hardware vulnerability unrelated to web APIs',
      'IDOR is a separate OWASP Top 10 category ranked A02:2025',
      'IDOR is one specific manifestation of Broken Access Control, not a separate OWASP Top 10 category',
      'IDOR only applies when SQL Injection is also present',
    ],
    correctIndex: 2,
    explanation:
      'Insecure Direct Object Reference (IDOR) is a well-known subtype/manifestation of Broken Access Control where user-supplied identifiers bypass missing object-level authorization checks.',
  },
  {
    id: 'q3',
    prompt: 'Which defense reliably mitigates object-level Broken Access Control on /api/users/:id/profile?',
    options: [
      'Switching sequential IDs (101, 102) to Base64-encoded IDs without server checks',
      'Hiding other users’ profile links inside the React frontend',
      'Comparing the server-verified session user ID against the target resource owner (or explicit RBAC/ABAC policy) and returning 403 Forbidden on mismatch',
      'Checking the HTTP Referer header in the browser',
    ],
    correctIndex: 2,
    explanation:
      'Encoding IDs or hiding UI links is security through obscurity. Authorization must be enforced server-side against trusted session identity using deny-by-default rules.',
  },
];
