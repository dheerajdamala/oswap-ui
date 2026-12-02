import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const INSECURE_DESIGN_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Building a Bank Without a Teller Door',
  simpleAnalogy:
    'Even if every brick is glued perfectly (bug-free code), if the architect forgot to draw a door lock on the side alley (Checkout_Bypass_Door) or put a turnstile at the ticket counter, bots can just walk straight to the vault.',
  simpleTakeaway:
    'Insecure Design means missing security safeguards in the blueprint itself—fixable only by redesigning the workflow, not tiny code typos.',
  technicalSummary:
    'A06:2025 Insecure Design covers missing threat modeling, multi-step workflow bypasses (client-trusted step tokens), unlimited resource consumption/scalping, and weak recovery questions.',
  technicalMechanics: [
    'Multi-step checkouts/resets trust client state (`step=3`) instead of verifying signed server-side state transitions.',
    'Predictable security questions (`mother maiden name`) or promo codes without velocity/rate controls allow automated brute force.',
  ],
  developerDetection: [
    'Perform threat modeling (STRIDE / abuse-case mapping) on every money, recovery, or privilege workflow.',
    'Test calling Step 3 endpoints directly before finishing Step 1/2.',
  ],
  developerPrevention: [
    'Enforce strict server-side finite state machines for sensitive multi-step flows.',
    'Design in rate limits, step-up MFA challenges, and anti-automation quotas from day one.',
  ],
};

export const INSECURE_DESIGN_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'des-vuln',
    label: 'Vulnerable: Client-Trusted Workflow',
    mode: 'vulnerable',
    actionId: 'workflow-bypass',
    defaultInput: 'step=confirm',
    queryTemplate: 'POST /checkout/{{INPUT}} (No OTP State Check, No Rate Limit)',
    lines: [
      {
        lineNumber: 1,
        code: 'app.post("/checkout/confirm", async (req, res) => {',
        seekSec: 1.8,
        actionId: 'workflow-bypass',
        highlightObjects: ['Bot_Attacker_Swarm', 'Checkout_Bypass_Door'],
        variableState: { otpVerified: 'NOT CHECKED', rateLimit: 'NONE' },
        explanation: 'Endpoint lets caller skip straight to Checkout_Bypass_Door.',
      },
      {
        lineNumber: 2,
        code: '  return grantOrderOrReset(req.body.userId); // Missing server state verification!',
        seekSec: 5.5,
        actionId: 'workflow-bypass',
        highlightObjects: ['Business_Vault', 'Design_Request_Token'],
        variableState: { vaultAccess: 'GRANTED WITHOUT OTP' },
        explanation: 'Business_Vault grants access even though Password_Reset_Counter was skipped.',
      },
    ],
  },
  {
    id: 'des-fixed',
    label: 'Redesigned: State Machine + Rate Limit',
    mode: 'fixed',
    actionId: 'threat-redesign',
    defaultInput: 'step=confirm',
    queryTemplate: 'POST /checkout/{{INPUT}} -> verifyState("OTP_OK") + rateLimit(5/min)',
    lines: [
      {
        lineNumber: 1,
        code: 'app.post("/checkout/confirm", rateLimit(5), requireState("OTP_VERIFIED"), handler);',
        seekSec: 3.0,
        actionId: 'threat-redesign',
        highlightObjects: ['Threat_Model_Blueprint', 'Rate_Limiter_Turnstile'],
        variableState: { rateLimit: '5/min', requiredState: 'OTP_VERIFIED' },
        explanation: 'Threat_Model_Blueprint enforces both velocity limits and strict server-side workflow state.',
      },
      {
        lineNumber: 2,
        code: '// Unverified bots or step-skippers receive HTTP 429 / 403 immediately',
        seekSec: 2.2,
        actionId: 'verify-design',
        highlightObjects: ['Rate_Limiter_Turnstile', 'Bot_Attacker_Swarm'],
        variableState: { botResult: '429 BLOCKED' },
        explanation: 'Rate_Limiter_Turnstile blocks automated abuse cleanly.',
      },
    ],
  },
];

export const INSECURE_DESIGN_SECTIONS: EducationalSection[] = [
  {
    id: 'design-intro',
    stepNumber: 1,
    title: 'Architecture vs Implementation Bug',
    subtitle: 'Why clean code can still be insecure',
    summary: 'An endpoint free of SQLi or XSS can still lose money or accounts if its business workflow is designed without security controls.',
    keyPoints: [{ heading: 'Threat Modeling', detail: 'Ask how an attacker could abuse legitimate features at scale.' }],
    linkedActionId: 'valid-workflow',
  },
  {
    id: 'design-vectors',
    stepNumber: 2,
    title: 'Workflow Skips & Unlimited Guesses',
    subtitle: 'Abusing trust in step ordering and velocity',
    summary: 'Skipping OTP steps or brute-forcing promo codes relies on missing design limits rather than memory corruption.',
    keyPoints: [{ heading: 'Server State', detail: 'Never let client query parameters dictate workflow stage.' }],
    linkedActionId: 'workflow-bypass',
  },
  {
    id: 'design-prevention',
    stepNumber: 3,
    title: 'Secure-by-Design Patterns',
    subtitle: 'State machines, quotas, and abuse resistance',
    summary: 'Combine threat modeling, strict state transitions, and rate limiting into core requirements.',
    keyPoints: [{ heading: 'Plausible Abuse Cases', detail: 'Test velocity limits and step-skip attacks in CI.' }],
    linkedActionId: 'threat-redesign',
  },
];

export const INSECURE_DESIGN_CODE: CodeComparisonBlock = {
  title: 'Trusting Client Step vs Enforcing Server State Machine',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (Workflow Bypass Allowed)',
  vulnerableCode: `app.post('/reset/finish', async (req, res) => {
  await updatePassword(req.body.userId, req.body.newPassword);
  res.json({ ok: true });
});`,
  fixedTitle: 'Secure Design (State Machine + Rate Limit)',
  fixedCode: `app.post('/reset/finish', resetLimiter, async (req, res) => {
  if (req.session.resetStage !== 'MFA_VERIFIED') return res.status(403).end();
  req.session.resetStage = 'CONSUMED';
  await updatePassword(req.session.userId, req.body.newPassword);
});`,
};

export const INSECURE_DESIGN_QUIZ: QuizQuestion[] = [
  {
    id: 'q-design-1',
    prompt: 'What separates Insecure Design (A06:2025) from a simple coding bug?',
    options: [
      'A missing semicolon',
      'Missing architectural controls (like workflow state checks or rate limits) even when code compiles and runs cleanly',
      'Using TypeScript instead of JavaScript',
      'Using HTTPS',
    ],
    correctIndex: 1,
    explanation: 'Insecure Design originates from absent threat modeling and missing security controls in the system design itself.',
  },
];
