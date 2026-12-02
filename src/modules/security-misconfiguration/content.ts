import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const SECURITY_MISCONFIGURATION_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'The Unlocked House & Tape Under the Mat',
  simpleAnalogy:
    'Imagine buying a brand-new house with a strong front door—but keeping the factory spare key "1234" taped under the welcome mat and leaving a megaphone connected to your diary. Anyone walking by can open the door and hear your secrets!',
  simpleTakeaway:
    'Security Misconfiguration happens when strong security tools are left on unsafe "factory default" settings instead of being locked down before launch.',
  technicalSummary:
    'A02:2025 Security Misconfiguration occurs when applications, frameworks, cloud buckets, or servers ship with default credentials, overly permissive CORS/IAM policies, verbose debug stack traces, or unnecessary open ports/services.',
  technicalMechanics: [
    'Default admin accounts (`admin/admin`, `root/toor`) remain active in production.',
    'Development flags (`NODE_ENV=development`, `DEBUG=True`) expose stack traces, `.env` keys, and SQL queries on HTTP 500 errors.',
    'Cloud storage buckets or object ACLs default to public-read, leaking backups and assets.',
  ],
  developerDetection: [
    'Run automated IaC & config scanners (Checkov, Trivy, tfsec) in CI/CD before deploy.',
    'Verify `NODE_ENV=production`, security headers (CSP, HSTS, X-Content-Type-Options), and disabled `/debug` or directory listing endpoints.',
    'Audit cloud IAM policies and S3/GCS bucket public-access blocks regularly.',
  ],
  developerPrevention: [
    'Automate repeatable hardened environments (Terraform/Docker) with deny-by-default baselines.',
    'Disable default accounts and enforce secret rotation + MFA for all admin consoles.',
    'Return generic error messages to users while logging detailed diagnostics strictly server-side.',
  ],
};

export const SECURITY_MISCONFIGURATION_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'misconf-vuln',
    label: 'Vulnerable: Debug & Defaults ON',
    mode: 'vulnerable',
    actionId: 'error-exposure',
    defaultInput: 'NODE_ENV=development',
    queryTemplate: 'Server Boot Config: {{INPUT}} | ADMIN_PASS="1234" | S3_ACL="public-read"',
    lines: [
      {
        lineNumber: 1,
        code: 'const config = { debugErrors: true, defaultAdminPass: "1234" };',
        seekSec: 1.5,
        actionId: 'default-setup',
        highlightObjects: ['Admin_User', 'Configuration_Panel'],
        variableState: { debugErrors: 'true', defaultAdminPass: '"1234"' },
        explanation: 'Server launches with insecure factory settings still active.',
      },
      {
        lineNumber: 2,
        code: 'app.post("/admin", checkDefaultPass); // Accepts admin / 1234',
        seekSec: 3.8,
        actionId: 'default-creds',
        highlightObjects: ['Attacker', 'Admin_Console_Door'],
        variableState: { loginAttempt: 'admin/1234', adminDoor: 'UNLOCKED' },
        explanation: 'Attacker easily enters Admin_Console_Door using the factory default password.',
      },
      {
        lineNumber: 3,
        code: 'app.use((err, req, res, next) => res.status(500).json({ stack: err.stack, env: process.env }));',
        seekSec: 3.2,
        actionId: 'error-exposure',
        highlightObjects: ['Debug_Error_Screen', 'Sensitive_Config_Vault'],
        variableState: { leakedSecret: 'DB_PASS=prod_secret_99', stackTrace: 'EXPOSED' },
        explanation: 'Verbose error handler broadcasts stack trace and environment secrets to the user.',
      },
    ],
  },
  {
    id: 'misconf-fixed',
    label: 'Hardened: Secure Production Baseline',
    mode: 'fixed',
    actionId: 'harden-config',
    defaultInput: 'NODE_ENV=production',
    queryTemplate: 'Server Boot Config: {{INPUT}} | DEFAULT_ADMIN=disabled | S3_ACL="private"',
    lines: [
      {
        lineNumber: 1,
        code: 'const config = { debugErrors: false, requireMfaAdmin: true, publicBucket: false };',
        seekSec: 2.2,
        actionId: 'harden-config',
        highlightObjects: ['Admin_User', 'Configuration_Panel'],
        variableState: { debugErrors: 'false', publicBucket: 'false' },
        explanation: 'All three toggles flip to hardened production defaults.',
      },
      {
        lineNumber: 2,
        code: 'app.use(helmet()); app.disable("x-powered-by");',
        seekSec: 5.5,
        actionId: 'harden-config',
        highlightObjects: ['Security_Hardening_Shield', 'Web_App_Server'],
        variableState: { securityHeaders: 'ENFORCED', adminDoor: 'LOCKED' },
        explanation: 'Purple Security_Hardening_Shield deploys and hides framework fingerprints.',
      },
      {
        lineNumber: 3,
        code: 'app.use((err, req, res, next) => res.status(500).json({ error: "Internal Error" }));',
        seekSec: 2.5,
        actionId: 'verify-hardened',
        highlightObjects: ['Attacker', 'Security_Hardening_Shield'],
        variableState: { externalResponse: '{"error":"Internal Error"}', secretsLeaked: 'NONE' },
        explanation: 'Probes are blocked and internal details stay safely inside server logs.',
      },
    ],
  },
];

export const SECURITY_MISCONFIGURATION_SECTIONS: EducationalSection[] = [
  {
    id: 'misconf-intro',
    stepNumber: 1,
    title: 'Factory Defaults Left Wide Open',
    subtitle: 'Why shipping default settings is risky',
    summary:
      'Frameworks and cloud services prioritize quick setup out of the box—leaving sample accounts, open buckets, and developer error pages enabled unless explicitly hardened.',
    keyPoints: [
      {
        heading: 'Default Accounts & Passwords',
        detail: 'Built-in admin consoles often ship with `admin/admin` or `admin/1234`.',
      },
      {
        heading: 'Over-Permissive Cloud Storage',
        detail: 'Public read/write permissions expose internal documents and backups.',
      },
    ],
    linkedActionId: 'default-setup',
  },
  {
    id: 'misconf-vectors',
    stepNumber: 2,
    title: 'Default Credential Takeover',
    subtitle: 'Automated bots scan for factory logins',
    summary:
      'Attackers continuously scan public IPs for known default admin portals—walking right in without needing any advanced exploit.',
    keyPoints: [
      {
        heading: 'Unchanged Admin Panels',
        detail: 'Exposed `/admin` or `/phpmyadmin` panels with default keys give full control.',
      },
      {
        heading: 'Unused Features & Ports',
        detail: 'Leaving sample apps, SSH password auth, or test endpoints active widens attack surface.',
      },
    ],
    linkedActionId: 'default-creds',
  },
  {
    id: 'misconf-impact',
    stepNumber: 3,
    title: 'Verbose Stack Traces & Secret Leaks',
    subtitle: 'When error pages reveal too much',
    summary:
      'Leaving debug mode ON in production turns every harmless error into a billboard showing file paths, SQL queries, and `.env` secrets.',
    keyPoints: [
      {
        heading: 'Information Disclosure',
        detail: 'Stack traces reveal exact library versions and internal architecture.',
      },
      {
        heading: 'Credential Exposure',
        detail: 'Debug dumps often print `process.env` API keys and database passwords.',
      },
    ],
    linkedActionId: 'error-exposure',
  },
  {
    id: 'misconf-prevention',
    stepNumber: 4,
    title: 'Hardening & Secure Baselines',
    subtitle: 'Repeatable, automated configuration security',
    summary:
      'Harden environments automatically via Infrastructure as Code, disable debug pages, enforce security headers, and rotate all default keys.',
    keyPoints: [
      {
        heading: 'Minimal & Hardened Setup',
        detail: 'Disable unused features, ports, sample accounts, and directory listings.',
      },
      {
        heading: 'Generic External Errors',
        detail: 'Show friendly generic errors externally; send full stack traces only to secure logs.',
      },
    ],
    linkedActionId: 'harden-config',
  },
];

export const SECURITY_MISCONFIGURATION_CODE: CodeComparisonBlock = {
  title: 'Express Production Configuration',
  language: 'typescript',
  vulnerableTitle: 'Misconfigured: Debug Stack & Weak Defaults',
  vulnerableCode: `app.use(cors({ origin: '*' }));
// DANGEROUS: Exposes full stack trace and env config in production!
app.use((err, req, res, next) => {
  res.status(500).json({ message: err.message, stack: err.stack, env: process.env });
});`,
  fixedTitle: 'Hardened: Helmet Headers + Strict CORS + Generic Error',
  fixedCode: `app.disable('x-powered-by');
app.use(helmet());
app.use(cors({ origin: ['https://app.example.com'] }));
app.use((err, req, res, next) => {
  logger.error({ err, requestId: req.id });
  res.status(500).json({ error: 'Something went wrong', requestId: req.id });
});`,
};

export const SECURITY_MISCONFIGURATION_QUIZ: QuizQuestion[] = [
  {
    id: 'misconf-q1',
    prompt:
      'A web app crashes in production and returns a yellow debug page containing file paths, database queries, and `DB_PASSWORD`. Which OWASP A02:2025 issue is this?',
    options: [
      'Cryptographic Failure',
      'Security Misconfiguration (verbose error/debug mode left enabled)',
      'Cross-Site Request Forgery',
      'Race Condition',
    ],
    correctIndex: 1,
    explanation:
      'Leaving debug mode or verbose stack traces enabled in production is a classic Security Misconfiguration.',
  },
];
