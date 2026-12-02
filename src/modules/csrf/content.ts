import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const CSRF_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Tricking a Postman Into Delivering a Fake Signed Letter',
  simpleAnalogy:
    'Because the bank only checks your house stamp on the envelope—and your browser puts that stamp on every letter addressed to the bank—an attacker tricks your browser into mailing a hidden transfer slip while you look at a cat video.',
  simpleTakeaway:
    'Require a secret confirmation code inside the webpage (`CSRF token`) plus `SameSite` cookies so outside websites cannot submit bank actions.',
  technicalSummary:
    'Cross-Site Request Forgery abuses ambient browser credentials (cookies, Basic Auth) on state-changing HTTP endpoints lacking unguessable anti-CSRF tokens or SameSite cookie restrictions.',
  technicalMechanics: [
    'Victim is logged into `bank.app` with an active session cookie.',
    'Third-party page auto-submits a hidden HTML `<form>` or `fetch` request to `bank.app/api/transfer`.',
    'Browser automatically attaches ambient cookies unless blocked by `SameSite=Lax/Strict`, tricking the server.',
  ],
  developerDetection: [
    'Check every state-changing route (`POST`, `PUT`, `DELETE`) for CSRF token validation or custom header checks.',
    'Verify `Set-Cookie` headers include `SameSite=Lax` (or `Strict`) along with `HttpOnly` and `Secure`.',
  ],
  developerPrevention: [
    'Validate cryptographic CSRF tokens (synchronizer or double-submit pattern) on state-changing requests.',
    'Configure session cookies with `SameSite=Lax` or `Strict`, and use JSON APIs with `Content-Type: application/json` + CORS restrictions.',
  ],
};

export const CSRF_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'csrf-vuln',
    label: 'Vulnerable: Cookie-Only POST',
    mode: 'vulnerable',
    actionId: 'forged-cookie-transfer',
    defaultInput: '<form action="https://bank.app/api/transfer" method="POST">',
    queryTemplate: 'POST /api/transfer Cookie: sid=alice_8f2 (Origin: promo.evil)',
    lines: [
      {
        lineNumber: 1,
        code: '// Victim visits promo.evil while still logged into bank.app',
        seekSec: 1.5,
        actionId: 'evil-auto-submit',
        highlightObjects: ['Evil_Promo_Site', 'Forged_Form_Request'],
        variableState: { victimOrigin: 'https://promo.evil', target: 'https://bank.app/api/transfer' },
        explanation: 'Hidden form auto-submits cross-origin POST request.',
      },
      {
        lineNumber: 2,
        code: 'Cookie: sid=alice_8f2 // Auto-attached by browser!',
        seekSec: 2.5,
        actionId: 'forged-cookie-transfer',
        highlightObjects: ['Session_Cookie_Tag', 'Bank_Transfer_API'],
        variableState: { sameSite: 'None (Missing)', cookieSent: 'true' },
        explanation: 'Browser blindly includes Alice’s ambient session cookie.',
      },
      {
        lineNumber: 3,
        code: 'app.post("/api/transfer", requireCookieOnly, transferMoney);',
        seekSec: 5.8,
        actionId: 'forged-cookie-transfer',
        highlightObjects: ['Transfer_Authorization_Gate', 'Account_Ledger_Vault'],
        variableState: { csrfChecked: 'false', transferResult: '-$1,000 EXECUTED' },
        explanation: 'Server cannot distinguish victim click from forged cross-site form.',
      },
    ],
  },
  {
    id: 'csrf-safe',
    label: 'Fixed: CSRF Token + SameSite=Lax',
    mode: 'fixed',
    actionId: 'verify-csrf-blocked',
    defaultInput: 'Missing X-CSRF-Token',
    queryTemplate: 'verifyCsrf(req.headers["x-csrf-token"], session.csrfSecret)',
    lines: [
      {
        lineNumber: 1,
        code: 'res.cookie("sid", token, { httpOnly: true, secure: true, sameSite: "lax" });',
        seekSec: 3.5,
        actionId: 'fix-csrf-token',
        highlightObjects: ['Session_Cookie_Tag', 'CSRF_Token_Guard'],
        variableState: { sameSite: 'Lax', cookieSentCrossSitePost: 'false' },
        explanation: 'Modern browsers omit SameSite=Lax cookies on cross-site POST forms.',
      },
      {
        lineNumber: 2,
        code: 'if (!timingSafeEqual(req.body.csrfToken, req.session.csrfToken)) return res.sendStatus(403);',
        seekSec: 5.5,
        actionId: 'verify-csrf-blocked',
        highlightObjects: ['CSRF_Token_Guard', 'Forged_Form_Request'],
        variableState: { httpStatus: '403 Forbidden', ledgerModified: 'false' },
        explanation: 'Attacker site cannot read Alice’s per-session CSRF token due to Same-Origin Policy.',
      },
    ],
  },
];

export const CSRF_SECTIONS: EducationalSection[] = [
  { id: 'csrf-intro', stepNumber: 1, title: 'Ambient Cookie Authentication', subtitle: 'Why browsers auto-send cookies', summary: 'Browsers attach domain cookies to every matching request regardless of which tab or website triggered it.', keyPoints: [{ heading: 'First-Party vs Cross-Site', detail: 'Without anti-CSRF checks, the server sees an authentic cookie on a forged cross-site POST.' }, { heading: 'State-Changing Target', detail: 'GET routes must never mutate state; POST/PUT/DELETE routes require explicit CSRF protection.' }], linkedActionId: 'normal-transfer' },
  { id: 'csrf-mechanics', stepNumber: 2, title: 'Hidden Auto-Submitting Forms', subtitle: 'How promo.evil triggers bank.app', summary: 'A hidden `<form>` + `form.submit()` executes immediately when the user loads a malicious page.', keyPoints: [{ heading: 'Zero CORS Preflight', detail: 'Simple HTML form submissions bypass CORS preflight checks entirely.' }, { heading: 'Silent Execution', detail: 'The victim rarely notices the background iframe redirect.' }], linkedActionId: 'evil-auto-submit' },
  { id: 'csrf-impact', stepNumber: 3, title: 'Impact: Unauthorized State Mutation', subtitle: 'Transfers, email changes, privilege grants', summary: 'Attackers force authenticated victims to trigger transfers, alter recovery emails, or create admin keys.', keyPoints: [{ heading: 'Full User Authority', detail: 'Actions run under the logged-in user’s real privileges and IP.' }, { heading: 'Invisible Until Audited', detail: 'Logs look like normal authenticated user requests.' }], linkedActionId: 'forged-cookie-transfer' },
  { id: 'csrf-prevention', stepNumber: 4, title: 'Prevention: CSRF Tokens & SameSite', subtitle: 'Cryptographic intent proof', summary: 'Pair unpredictable per-session synchronizer tokens with `SameSite=Lax/Strict` cookies and strict CORS.', keyPoints: [{ heading: 'Synchronizer / Double-Submit Tokens', detail: 'Third-party origins cannot read secret tokens from your page due to Same-Origin Policy.' }, { heading: 'SameSite=Lax + Origin Check', detail: 'Withholds session cookies on cross-site POST forms automatically.' }], linkedActionId: 'fix-csrf-token' },
];

export const CSRF_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Express Transfer Endpoint CSRF Protection',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Trusts Session Cookie Alone',
  vulnerableCode: `app.post('/api/transfer', requireSession, async (req, res) => {
  // DANGEROUS: Any third-party <form> can trigger this if cookie arrives
  await ledger.transfer(req.user.id, req.body.to, Number(req.body.amount));
  res.json({ ok: true });
});`,
  fixedTitle: 'Fixed: SameSite Cookie + CSRF Token Validation',
  fixedCode: `app.post('/api/transfer', requireSession, verifyCsrfToken, async (req, res) => {
  // SAFE: SameSite=Lax cookie + secret token verified in timing-safe check
  await ledger.transfer(req.user.id, req.body.to, Number(req.body.amount));
  res.json({ ok: true });
});`,
};

export const CSRF_QUIZ: QuizQuestion[] = [
  {
    id: 'csrf-q1',
    prompt: 'Why does CORS alone fail to prevent classic `<form method="POST">` CSRF attacks?',
    options: [
      'HTML forms trigger CORS preflight only on HTTPS',
      'Simple HTML form POSTs are sent cross-origin without a CORS preflight check, so the server still executes the request',
      'CORS encrypts cookies automatically',
      'Forms only work on localhost',
    ],
    correctIndex: 1,
    explanation: 'Browser Same-Origin Policy blocks reading responses, not sending simple cross-origin HTML form requests.',
  },
  {
    id: 'csrf-q2',
    prompt: 'Why can an attacker page NOT guess or read a valid synchronizer CSRF token from `bank.app`?',
    options: [
      'The Same-Origin Policy prevents third-party scripts from reading responses/DOM of `bank.app`',
      'CSRF tokens are stored in DNS TXT records',
      'HTML forms refuse strings longer than 8 bytes',
      'SameSite disables JavaScript globally',
    ],
    correctIndex: 0,
    explanation: 'Cross-origin sites can forge outbound requests, but Same-Origin Policy prevents reading the victim’s page/token.',
  },
];
