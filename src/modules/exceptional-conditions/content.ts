import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const EXCEPTIONAL_CONDITIONS_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Why a Broken Traffic Light Should Turn All Red, Not All Green',
  simpleAnalogy:
    'If a traffic light loses power and turns every light GREEN (Fail Open), cars crash immediately. A safe system fails CLOSED (all lights RED / locked barrier) and cleans up half-finished work safely when something breaks.',
  simpleTakeaway:
    'Never ignore or fail-open on unexpected errors—always default to DENY, roll back partial database writes, and recover gracefully.',
  technicalSummary:
    'A10:2025 Mishandling of Exceptional Conditions (new in OWASP Top 10:2025) addresses failing open on auth/payment errors, empty or swallowed catch blocks, unhandled edge cases (`null`, `NaN`, timeouts), missing database rollbacks, and resource exhaustion.',
  technicalMechanics: [
    'Fail-open `try/catch` (`let ok = true; try { ok = checkAuth(); } catch {}`) grants access when exceptions occur.',
    'Interrupted multi-step transactions without DB rollbacks leave partial credits or corrupted inventory.',
    'Missing timeouts or unbounded retries let single bad requests stall worker pools (DoS).',
  ],
  developerDetection: [
    'Audit all `try/catch` blocks for default-true variables, empty catches, or unrolled-back writes.',
    'Fuzz API boundaries with `null`, negative numbers, huge payloads, and simulated downstream timeouts.',
  ],
  developerPrevention: [
    'Enforce fail-closed defaults (`let authorized = false`), catch specific errors safely, and log telemetry.',
    'Wrap multi-step state mutations in atomic DB transactions (`BEGIN ... ROLLBACK`) and add timeouts + circuit breakers.',
  ],
};

export const EXCEPTIONAL_CONDITIONS_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'exc-vuln',
    label: 'Vulnerable: Fail-Open Catch & No Rollback',
    mode: 'vulnerable',
    actionId: 'fail-open-impact',
    defaultInput: 'null',
    queryTemplate: 'POST /pay amount={{INPUT}} -> catch(err) { allow = true; } (Fail Open!)',
    lines: [
      {
        lineNumber: 1,
        code: 'let allow = true; // DANGEROUS DEFAULT! Breaks fail-closed rule',
        seekSec: 2.0,
        actionId: 'unhandled-crash',
        highlightObjects: ['Chaos_Attacker', 'Exception_Storm_Cloud'],
        variableState: { amount: 'null', thrown: 'TypeError' },
        explanation: 'Unexpected null throws during Payment_Auth_Router processing.',
      },
      {
        lineNumber: 2,
        code: 'try { allow = await verifyPayment(req.body); } catch (e) {} // Fails OPEN!',
        seekSec: 3.5,
        actionId: 'fail-open-impact',
        highlightObjects: ['Fail_Open_Gate', 'Transaction_Ledger_Vault'],
        variableState: { allow: 'true (FAIL OPEN!)', ledgerState: 'CORRUPTED' },
        explanation: 'Swallowed error leaves allow=true; Fail_Open_Gate springs wide open!',
      },
    ],
  },
  {
    id: 'exc-fixed',
    label: 'Fixed: Fail-Closed + Atomic Rollback',
    mode: 'fixed',
    actionId: 'fail-closed-fix',
    defaultInput: 'null',
    queryTemplate: 'POST /pay amount={{INPUT}} -> catch { rollback(); return 503; }',
    lines: [
      {
        lineNumber: 1,
        code: 'let allow = false; // Strict fail-closed default',
        seekSec: 2.5,
        actionId: 'fail-closed-fix',
        highlightObjects: ['Circuit_Breaker_Engine', 'Fail_Closed_Barrier'],
        variableState: { defaultAllow: 'false', circuitBreaker: 'ARMED' },
        explanation: 'Circuit_Breaker_Engine sets deny-by-default before any checks run.',
      },
      {
        lineNumber: 2,
        code: 'catch (err) { await tx.rollback(); return res.status(503).json({ error: "Retry safely" }); }',
        seekSec: 3.0,
        actionId: 'verify-resilient',
        highlightObjects: ['Fail_Closed_Barrier', 'Transaction_Ledger_Vault'],
        variableState: { status: '503 FAIL CLOSED', dbIntegrity: 'INTACT' },
        explanation: 'Fail_Closed_Barrier stays locked while Transaction_Ledger_Vault rolls back cleanly.',
      },
    ],
  },
];

export const EXCEPTIONAL_CONDITIONS_SECTIONS: EducationalSection[] = [
  {
    id: 'exc-intro',
    stepNumber: 1,
    title: 'Designing for Failure Paths',
    subtitle: 'What happens when inputs or dependencies break?',
    summary: 'Real networks time out and users send malformed inputs; security holds only if failure branches stay locked.',
    keyPoints: [{ heading: 'Default Deny', detail: 'Initialize authorization flags to false, never true.' }],
    linkedActionId: 'normal-tx',
  },
  {
    id: 'exc-vectors',
    stepNumber: 2,
    title: 'Fail-Open Logic & Partial State',
    subtitle: 'Swallowed catches and unrolled-back writes',
    summary: 'Failing open grants access on crashes, while partial non-atomic DB writes corrupt ledgers and balances.',
    keyPoints: [{ heading: 'Atomic Transactions', detail: 'Use `COMMIT` / `ROLLBACK` around multi-step writes.' }],
    linkedActionId: 'fail-open-impact',
  },
  {
    id: 'exc-prevention',
    stepNumber: 3,
    title: 'Circuit Breakers & Graceful Recovery',
    subtitle: 'Resilient error boundaries in A10:2025',
    summary: 'Enforce strict schema validation, timeouts, circuit breakers, and explicit fail-closed error handlers.',
    keyPoints: [{ heading: 'Chaos Testing', detail: 'Test timeout and null-input failure modes automatically.' }],
    linkedActionId: 'fail-closed-fix',
  },
];

export const EXCEPTIONAL_CONDITIONS_CODE: CodeComparisonBlock = {
  title: 'Fail-Open Try/Catch vs Fail-Closed Atomic Handler',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (Fails Open & Leaves Partial State)',
  vulnerableCode: `let authorized = true;
try {
  authorized = await verifyBalanceAndFraud(req);
} catch (err) { /* ignore error! */ }
if (authorized) await shipOrder(req.body.orderId);`,
  fixedTitle: 'Secure (Fail Closed + Atomic Rollback + Timeout)',
  fixedCode: `let authorized = false;
await db.transaction(async (tx) => {
  try {
    authorized = await verifyWithTimeout(req, 3000);
    if (!authorized) throw new ForbiddenError();
    await shipOrder(tx, req.body.orderId);
  } catch (err) {
    await tx.rollback();
    throw err; // Handler returns safe 503 / 403
  }
});`,
};

export const EXCEPTIONAL_CONDITIONS_QUIZ: QuizQuestion[] = [
  {
    id: 'q-exc-1',
    prompt: 'What should a payment or authorization check do when an unexpected timeout or null exception occurs?',
    options: [
      'Fail CLOSED (deny the request), roll back any partial DB changes, and return a safe error without stack traces',
      'Fail OPEN so legitimate users aren’t inconvenienced',
      'Return `process.env` in the HTTP 500 JSON',
      'Retry infinitely inside the same request thread',
    ],
    correctIndex: 0,
    explanation: 'Fail-closed defaults plus atomic rollbacks ensure unexpected crashes never turn into security bypasses.',
  },
];
