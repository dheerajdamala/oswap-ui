import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const IDOR_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Opening Someone Else’s Locker Just by Changing the Number on Your Ticket',
  simpleAnalogy:
    'Imagine coat-check tickets numbered 1001, 1002, 1003. If the attendant checks that you have *a* valid admission wristband, hands you coat #1002 just because you crossed out 1001 and wrote 1002, anyone can steal every coat in the room!',
  simpleTakeaway:
    'Always verify that the logged-in user actually owns the specific record (`WHERE id = $1 AND user_id = $2`), and avoid predictable numbers.',
  technicalSummary:
    'Insecure Direct Object Reference (IDOR) is a Broken Object-Level Authorization (BOLA) flaw where endpoints look up database/storage objects using user-supplied IDs without verifying caller ownership.',
  technicalMechanics: [
    'Caller authenticates legitimately (`req.user.id = u_1`), passing global `requireAuth` middleware.',
    'Endpoint accepts object ID (`/api/invoices/1002`) from path, query, or JSON body.',
    'Database queries by `id` alone without asserting `owner_id === req.user.id`.',
  ],
  developerDetection: [
    'Inspect every `GET/PUT/PATCH/DELETE /:id` route—having `requireAuth` is NOT authorization.',
    'Check DB queries for missing tenant/user predicates (`AND account_id = req.user.accountId`).',
  ],
  developerPrevention: [
    'Scope every data access query or policy check by the authenticated caller’s identity (`req.user.id` / tenant ID).',
    'Combine mandatory server-side ownership ACLs with random UUIDs (never rely on UUIDs alone without ACLs).',
  ],
};

export const IDOR_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'idor-vuln',
    label: 'Vulnerable: Lookup by ID Without Owner Check',
    mode: 'vulnerable',
    actionId: 'numeric-id-tamper',
    defaultInput: '1002',
    queryTemplate: 'SELECT * FROM invoices WHERE id = $1;',
    lines: [
      { lineNumber: 1, code: 'app.get("/api/invoices/:id", requireAuth, async (req, res) => {', seekSec: 0.8, actionId: 'numeric-id-tamper', highlightObjects: ['Web_Invoice_Portal'], variableState: { reqUser: 'u_alice', requestedId: '1002' }, explanation: 'Middleware verifies user is logged in, NOT that they own invoice 1002.' },
      { lineNumber: 2, code: 'const row = await db.query("SELECT * FROM invoices WHERE id = $1", [req.params.id]);', seekSec: 5.2, actionId: 'numeric-id-tamper', highlightObjects: ['UUID_Lookup_Engine', 'Invoice_Archive_Vault'], variableState: { sqlWhere: 'id = 1002 (NO owner check!)' }, explanation: 'Lookup trusts client-supplied ID directly.' },
      { lineNumber: 3, code: 'return res.json(row.rows[0]); // Returns Bob’s invoice!', seekSec: 5.0, actionId: 'bob-invoice-leak', highlightObjects: ['Invoice_1002_Bob', 'Invoice_Archive_Vault'], variableState: { ownerId: 'u_bob', status: '200 LEAKED' }, explanation: 'Horizontal privilege escalation exposes another user’s private invoice.' },
    ],
  },
  {
    id: 'idor-safe',
    label: 'Fixed: Scoped Ownership Query + UUID',
    mode: 'fixed',
    actionId: 'verify-idor-blocked',
    defaultInput: '1002',
    queryTemplate: 'SELECT * FROM invoices WHERE id = $1 AND user_id = $2;',
    lines: [
      { lineNumber: 1, code: 'const row = await db.query("SELECT * FROM invoices WHERE id = $1 AND user_id = $2", [req.params.id, req.user.id]);', seekSec: 3.5, actionId: 'fix-ownership-acl', highlightObjects: ['Ownership_ACL_Verifier', 'UUID_Lookup_Engine'], variableState: { id: '1002', user_id: 'u_alice' }, explanation: 'SQL enforces ownership right inside the data access query.' },
      { lineNumber: 2, code: 'if (!row.rows[0]) return res.status(403).json({ error: "Forbidden" });', seekSec: 5.5, actionId: 'verify-idor-blocked', highlightObjects: ['Ownership_ACL_Verifier', 'Invoice_1002_Bob'], variableState: { matched: '0', httpStatus: '403 Forbidden' }, explanation: 'Unauthorized cross-tenant access fails cleanly.' },
    ],
  },
];

export const IDOR_SECTIONS: EducationalSection[] = [
  { id: 'idor-intro', stepNumber: 1, title: 'Authentication vs. Object Authorization', subtitle: 'Why logging in is only half the check', summary: 'IDOR happens when an endpoint verifies WHO you are (authentication) but forgets to verify WHETHER you own object #1002 (authorization).', keyPoints: [{ heading: 'Horizontal Escalation', detail: 'Reading or modifying peer users’ data in the same role tier.' }, { heading: 'Vertical Escalation', detail: 'Accessing admin-owned resources via guessed IDs.' }], linkedActionId: 'normal-invoice-lookup' },
  { id: 'idor-mechanics', stepNumber: 2, title: 'Sequential ID Enumeration', subtitle: 'Automating 1001 -> 1002 -> 1003 loops', summary: 'Predictable sequential primary keys allow trivial automated scraping of every tenant record.', keyPoints: [{ heading: 'Predictable Keys', detail: 'Auto-increment integer IDs reveal scale and let scripts dump entire tables via APIs.' }, { heading: 'Hidden Body/Query Refs', detail: 'Check JSON bodies (`accountId`, `userId`) and GraphQL arguments too, not just URL paths.' }], linkedActionId: 'numeric-id-tamper' },
  { id: 'idor-impact', stepNumber: 3, title: 'Impact: Mass PII & Financial Exposure', subtitle: 'Ranked #1 in API Security (BOLA)', summary: 'Attackers dump invoices, medical charts, private messages, or overwrite other accounts’ settings.', keyPoints: [{ heading: 'Bulk Data Scraping', detail: 'Single IDOR endpoints frequently leak millions of customer records.' }, { heading: 'Account Mutation', detail: 'Writable IDOR (`PUT /users/1002`) enables full account takeover.' }], linkedActionId: 'bob-invoice-leak' },
  { id: 'idor-prevention', stepNumber: 4, title: 'Prevention: Enforce Server Ownership ACLs + UUIDs', subtitle: 'Query-scoped authorization', summary: 'Bind every object query to `req.user.id` (or derive tenant from session) and use non-sequential UUIDs.', keyPoints: [{ heading: 'Mandatory ACL Scoping', detail: 'Scope repository helpers (`findOwnedBy(id, currentUserId)`).' }, { heading: 'UUIDs Are Defense-in-Depth Only', detail: 'UUIDs hinder guessing, NOT replace real ownership authorization.' }], linkedActionId: 'fix-ownership-acl' },
];

export const IDOR_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Object-Level Ownership Check',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Queries by User-Supplied ID Only',
  vulnerableCode: `app.get('/api/invoices/:id', requireAuth, async (req, res) => {
  // DANGEROUS: Any authenticated user can pass another user's invoice ID
  const invoice = await invoicesRepo.findById(req.params.id);
  res.json(invoice);
});`,
  fixedTitle: 'Fixed: Mandatory Owner Scope + 403/404 Fail-Closed',
  fixedCode: `app.get('/api/invoices/:id', requireAuth, async (req, res) => {
  // SAFE: Record lookup strictly scoped to authenticated owner
  const invoice = await invoicesRepo.findByIdAndOwner(req.params.id, req.user.id);
  if (!invoice) return res.status(404).json({ error: 'Not found' });
  res.json(invoice);
});`,
};

export const IDOR_QUIZ: QuizQuestion[] = [
  {
    id: 'idor-q1',
    prompt: 'Are random UUIDv4 identifiers alone sufficient to fix an IDOR vulnerability?',
    options: [
      'Yes, UUIDs make server authorization checks unnecessary',
      'No—UUIDs only prevent sequential guessing; if a UUID leaks via logs, Referer, or shared links, only server ownership checks block unauthorized access',
      'Yes, as long as HTTPS is enabled',
      'No, because UUIDs cannot be indexed in SQL',
    ],
    correctIndex: 1,
    explanation: 'UUIDs are obscurity/anti-enumeration defense-in-depth, never a substitute for enforcing `owner_id === req.user.id`.',
  },
  {
    id: 'idor-q2',
    prompt: 'Which query pattern structurally prevents IDOR when retrieving a user’s invoice?',
    options: [
      'Checking `req.headers["referer"]`',
      'Filtering `WHERE id = $1 AND user_id = $2` using `req.user.id` from the verified server session',
      'Encrypting the numeric ID in Base64',
      'Disabling HTTP caching',
    ],
    correctIndex: 1,
    explanation: 'Scoping every DB read/write with the authenticated session user ID guarantees cross-tenant rows can never match.',
  },
];
