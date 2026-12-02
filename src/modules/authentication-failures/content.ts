import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const AUTHENTICATION_FAILURES_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'The Guessable Padlock & Stolen Visitor Sticker',
  simpleAnalogy:
    'If a building has a 4-digit lock anyone can try 1,000 times a minute (no lockout), and hands out reusable visitor stickers in plain URLs (?sid=101), strangers can walk right in pretending to be Alice.',
  simpleTakeaway:
    'Strong authentication combines hard-to-guess passwords, a second factor (MFA), attempt throttling, and unpredictable HttpOnly session tokens rotated on every login.',
  technicalSummary:
    'A07:2025 Authentication Failures include credential stuffing, brute force without throttling/lockout, weak passwords, session IDs exposed in URLs, missing session rotation on login, and absent multi-factor authentication.',
  technicalMechanics: [
    'Credential stuffing replays leaked email/password pairs from other breaches against unprotected login routes.',
    'Session fixation or URL-based session IDs leak tokens in browser history and server Referer logs.',
    'Failing to invalidate tokens on logout/password reset leaves hijacked sessions alive.',
  ],
  developerDetection: [
    'Check login/reset endpoints for missing rate limits or CAPTCHA/backoff.',
    'Inspect cookies for `HttpOnly`, `Secure`, `SameSite`, and CSPRNG entropy (128+ bits).',
  ],
  developerPrevention: [
    'Enforce MFA (FIDO2/WebAuthn or TOTP), per-account + IP rate limits, and breached-password checks.',
    'Regenerate a new CSPRNG session ID immediately upon authentication and store only in `HttpOnly; Secure; SameSite=Lax` cookies.',
  ],
};

export const AUTHENTICATION_FAILURES_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'auth-vuln',
    label: 'Vulnerable: No Lockout, No MFA, URL SID',
    mode: 'vulnerable',
    actionId: 'cred-stuffing',
    defaultInput: 'password123',
    queryTemplate: 'POST /login (user=alice, pass="{{INPUT}}") -> sid=101 (No MFA, No Rate Limit)',
    lines: [
      {
        lineNumber: 1,
        code: 'app.post("/login", (req, res) => { // Zero brute-force throttling!',
        seekSec: 2.0,
        actionId: 'cred-stuffing',
        highlightObjects: ['Credential_Stuffer', 'Brute_Force_Hammer'],
        variableState: { attemptsAllowed: 'UNLIMITED', lockout: 'DISABLED' },
        explanation: 'Brute_Force_Hammer strikes Login_Gatekeeper unlimited times.',
      },
      {
        lineNumber: 2,
        code: '  return res.redirect(`/dash?sid=${nextPredictableId++}`);',
        seekSec: 2.2,
        actionId: 'session-hijack',
        highlightObjects: ['Session_Badge', 'Protected_Dashboard'],
        variableState: { tokenEntropy: 'LOW (sid=101)', cookieFlags: 'EXPOSED IN URL' },
        explanation: 'Session_Badge appears in the URL and can be hijacked straight into Protected_Dashboard.',
      },
    ],
  },
  {
    id: 'auth-fixed',
    label: 'Secure: MFA + Rate Limit + HttpOnly Cookie',
    mode: 'fixed',
    actionId: 'mfa-lockout-fix',
    defaultInput: 'totp=482910',
    queryTemplate: 'POST /login + MFA({{INPUT}}) -> rotateSession() -> HttpOnly Secure Cookie',
    lines: [
      {
        lineNumber: 1,
        code: 'app.post("/login", loginLimiter, verifyPassword, verifyTOTP, (req, res) => {',
        seekSec: 2.2,
        actionId: 'mfa-lockout-fix',
        highlightObjects: ['MFA_Authenticator_Tower', 'Lockout_Shield'],
        variableState: { rateLimit: '5/15min', mfaRequired: 'TRUE' },
        explanation: 'Lockout_Shield blocks stuffing while MFA_Authenticator_Tower demands a 2FA code.',
      },
      {
        lineNumber: 2,
        code: '  const sid = crypto.randomBytes(32).toString("hex"); // Rotated CSPRNG token',
        seekSec: 4.8,
        actionId: 'verify-auth',
        highlightObjects: ['Session_Mint_Machine', 'Protected_Dashboard'],
        variableState: { sidBits: '256 bits', cookie: 'HttpOnly; Secure; SameSite=Lax' },
        explanation: 'Session_Mint_Machine issues an unpredictable cookie; stolen URL tokens are rejected.',
      },
    ],
  },
];

export const AUTHENTICATION_FAILURES_SECTIONS: EducationalSection[] = [
  {
    id: 'auth-intro',
    stepNumber: 1,
    title: 'Identity Proof & Sessions',
    subtitle: 'Proving who you are and keeping your badge safe',
    summary: 'Authentication verifies identity on login and preserves that proof through secure session tokens.',
    keyPoints: [{ heading: '2FA/MFA', detail: 'A stolen password alone cannot defeat MFA.' }],
    linkedActionId: 'valid-mfa',
  },
  {
    id: 'auth-vectors',
    stepNumber: 2,
    title: 'Credential Stuffing & Hijacking',
    subtitle: 'Automated guessing and leaked session IDs',
    summary: 'Missing lockouts permit thousands of guesses per minute, while URL/unrotated session tokens enable instant hijack.',
    keyPoints: [{ heading: 'Never Expose SIDs in URLs', detail: 'Always use HttpOnly Secure cookies.' }],
    linkedActionId: 'cred-stuffing',
  },
  {
    id: 'auth-prevention',
    stepNumber: 3,
    title: 'Hardened Authentication Controls',
    subtitle: 'MFA + Lockouts + CSPRNG Rotation',
    summary: 'Combine rate throttling, TOTP/WebAuthn MFA, and fresh session generation on login.',
    keyPoints: [{ heading: 'Invalidate on Logout', detail: 'Destroy server session state cleanly.' }],
    linkedActionId: 'mfa-lockout-fix',
  },
];

export const AUTHENTICATION_FAILURES_CODE: CodeComparisonBlock = {
  title: 'Predictable URL Session vs Rate-Limited MFA + CSPRNG Cookie',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (No Limit, No MFA, URL SID)',
  vulnerableCode: `app.post('/login', async (req, res) => {
  const user = await findUser(req.body.email, req.body.password);
  if (!user) return res.status(401).send('bad');
  res.redirect('/dashboard?sid=' + user.id);
});`,
  fixedTitle: 'Secure (Rate Limit + MFA + Rotated HttpOnly Cookie)',
  fixedCode: `app.post('/login', rateLimiter, async (req, res) => {
  const user = await verifyUserAndMfa(req.body.email, req.body.password, req.body.totp);
  const sid = crypto.randomBytes(32).toString('hex');
  res.cookie('sid', sid, { httpOnly: true, secure: true, sameSite: 'lax' });
  res.redirect('/dashboard');
});`,
};

export const AUTHENTICATION_FAILURES_QUIZ: QuizQuestion[] = [
  {
    id: 'q-auth-1',
    prompt: 'Why should session IDs NEVER be placed in URL query strings (like ?sid=101)?',
    options: [
      'URLs leak into browser history, proxy logs, screenshots, and Referer headers—allowing instant session hijacking',
      'URLs cannot hold numbers',
      'Cookies run faster in Blender',
      'HTTP GET disables TLS',
    ],
    correctIndex: 0,
    explanation: 'Session tokens belong in HttpOnly, Secure cookies regenerated upon authentication, never in URLs.',
  },
];
