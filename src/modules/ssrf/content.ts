import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const SSRF_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Using the Store Receptionist to Peek Into Staff-Only Rooms',
  simpleAnalogy:
    'If a reception phone system dials any extension a stranger types in, an outsider can make the receptionist call internal security vaults that nobody outside the building is allowed to dial directly.',
  simpleTakeaway:
    'Strictly allowlist permitted external destinations, block all private/metadata IP ranges after DNS resolution, and enforce IMDSv2.',
  technicalSummary:
    'Server-Side Request Forgery (SSRF) tricks a server into issuing outbound HTTP/TCP requests to internal VPC services, localhost ports, or cloud metadata endpoints (`169.254.169.254`).',
  technicalMechanics: [
    'Application accepts an arbitrary URL parameter (webhooks, PDF generators, image proxies).',
    'Attacker passes `http://169.254.169.254/...`, `http://127.0.0.1:8080/admin`, or DNS-rebinding domain.',
    'Server issues request using its privileged VPC network position and leaks response/status back.',
  ],
  developerDetection: [
    'Audit every `fetch`, `axios`, `curl`, `http.get`, or headless browser `page.goto()` taking user-supplied URLs.',
    'Test redirect chains (`302 Location: http://169.254.169.254/`) and decimal/IPv6 loopback encodings (`http://[::1]/`).',
  ],
  developerPrevention: [
    'Enforce strict host/scheme allowlists (`https:` only) and disable automatic HTTP redirects.',
    'Resolve DNS once, block private/loopback/link-local CIDRs on the resolved IP socket, and mandate Cloud IMDSv2.',
  ],
};

export const SSRF_CODE_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'ssrf-vuln',
    label: 'Vulnerable: Unchecked fetch(req.body.url)',
    mode: 'vulnerable',
    actionId: 'ssrf-metadata-pivot',
    defaultInput: 'http://169.254.169.254/latest/meta-data/iam/security-credentials/',
    queryTemplate: 'const resp = await fetch(req.body.url);',
    lines: [
      { lineNumber: 1, code: 'const url = req.body.url; // http://169.254.169.254/...', seekSec: 1.0, actionId: 'ssrf-metadata-pivot', highlightObjects: ['SSRF_Attacker', 'URL_Fetch_Payload'], variableState: { url: '169.254.169.254' }, explanation: 'Attacker supplies link-local cloud metadata URL.' },
      { lineNumber: 2, code: 'const res = await fetch(url); // Executed inside VPC!', seekSec: 5.5, actionId: 'ssrf-metadata-pivot', highlightObjects: ['Fetch_Worker_Engine', 'Cloud_Metadata_Service'], variableState: { srcIp: '10.0.4.18 (VPC Server)', dstIp: '169.254.169.254' }, explanation: 'Server reaches metadata service inaccessible from the public internet.' },
      { lineNumber: 3, code: 'return res.status(200).send(await res.text());', seekSec: 5.0, actionId: 'iam-secret-leak', highlightObjects: ['IAM_Secret_Leak', 'SSRF_Attacker'], variableState: { leaked: 'AccessKeyId + SecretAccessKey' }, explanation: 'Temporary cloud IAM credentials returned directly to attacker.' },
    ],
  },
  {
    id: 'ssrf-safe',
    label: 'Fixed: Allowlist + Resolved IP CIDR Guard',
    mode: 'fixed',
    actionId: 'verify-ssrf-blocked',
    defaultInput: 'http://169.254.169.254/',
    queryTemplate: 'assertPublicHttpsHost(url) + blockPrivateCidrs(resolvedIp)',
    lines: [
      { lineNumber: 1, code: 'const parsed = new URL(inputUrl); if (parsed.protocol !== "https:") throw 400;', seekSec: 2.0, actionId: 'fix-egress-allowlist', highlightObjects: ['Egress_Firewall_Gate'], variableState: { protocolCheck: 'HTTPS ONLY' }, explanation: 'Reject non-HTTPS schemes (http, file, gopher, dict).' },
      { lineNumber: 2, code: 'const { address } = await dns.lookup(parsed.hostname); if (isPrivateOrLinkLocal(address)) throw 403;', seekSec: 5.2, actionId: 'verify-ssrf-blocked', highlightObjects: ['Egress_Firewall_Gate', 'URL_Fetch_Payload'], variableState: { resolvedIp: '169.254.169.254', status: 'BLOCKED CIDR' }, explanation: 'Connect using pinned resolved IP and disable redirects to defeat TOCTOU DNS rebinding.' },
    ],
  },
];

export const SSRF_SECTIONS: EducationalSection[] = [
  { id: 'ssrf-intro', stepNumber: 1, title: 'Outbound Server Fetch Surface', subtitle: 'When backends make HTTP calls for users', summary: 'Features like avatar fetchers, webhook testers, and link previews let servers issue outbound HTTP requests.', keyPoints: [{ heading: 'Trusted Network Identity', detail: 'The server sits inside internal VPC subnets that external clients cannot reach.' }, { heading: 'Arbitrary URL Hazard', detail: 'Passing unvalidated user URLs gives attackers a proxy inside your VPC.' }], linkedActionId: 'normal-webhook-fetch' },
  { id: 'ssrf-mechanics', stepNumber: 2, title: 'Metadata & Loopback Pivoting', subtitle: 'Targeting 169.254.169.254 and localhost', summary: 'Cloud VMs expose role credentials on link-local IP `169.254.169.254`, reachable by any local server process.', keyPoints: [{ heading: 'Cloud IMDS', detail: 'AWS/GCP/Azure metadata APIs respond without credentials in IMDSv1.' }, { heading: 'DNS Rebinding & Redirects', detail: 'Validating a hostname string is bypassed by HTTP `302` redirects or alternate IP encodings.' }], linkedActionId: 'ssrf-metadata-pivot' },
  { id: 'ssrf-impact', stepNumber: 3, title: 'Impact: Cloud Credential Theft & Internal Scan', subtitle: 'Lateral movement across cloud infrastructure', summary: 'Stolen IAM role keys expose S3 buckets, databases, and internal microservices.', keyPoints: [{ heading: 'Full Cloud Role Compromise', detail: 'Attackers escalate from a web app bug to cloud infrastructure takeover.' }, { heading: 'Internal Port Probing', detail: 'Timing and error messages map hidden Redis/Admin services.' }], linkedActionId: 'iam-secret-leak' },
  { id: 'ssrf-prevention', stepNumber: 4, title: 'Prevention: Allowlists, Resolved-IP Firewall & IMDSv2', subtitle: 'Defense at app and cloud layers', summary: 'Combine strict domain allowlists, pinned-IP private CIDR blocking, disabled redirects, and IMDSv2.', keyPoints: [{ heading: 'DNS-Pinned CIDR Blocking', detail: 'Block RFC1918, loopback, and link-local IPs right before opening the socket.' }, { heading: 'Enforce Cloud IMDSv2', detail: 'Require session-bound headers that simple SSRF GETs cannot craft.' }], linkedActionId: 'fix-egress-allowlist' },
];

export const SSRF_CODE_COMPARISON: CodeComparisonBlock = {
  title: 'Server URL Fetcher Validation',
  language: 'typescript',
  vulnerableTitle: 'Vulnerable: Direct Outbound Fetch',
  vulnerableCode: `app.post('/api/fetch-avatar', async (req, res) => {
  // DANGEROUS: Allows http://169.254.169.254 and internal 10.x services
  const upstream = await fetch(req.body.url);
  res.send(await upstream.text());
});`,
  fixedTitle: 'Fixed: HTTPS Allowlist + Resolved IP Block + No Redirects',
  fixedCode: `app.post('/api/fetch-avatar', async (req, res) => {
  const safeIp = await resolveAndAssertPublicIp(req.body.url, ['cdn.example.org']);
  const upstream = await fetchPinnedHttps(req.body.url, safeIp, { redirect: 'error' });
  res.send(await upstream.text());
});`,
};

export const SSRF_QUIZ: QuizQuestion[] = [
  {
    id: 'ssrf-q1',
    prompt: 'Why is simply checking `if (url.includes("169.254"))` insufficient to prevent SSRF?',
    options: [
      'Because attackers can bypass string checks via 302 redirects, DNS records pointing to 169.254.169.254, IPv6 mapping, or integer IP representations',
      'Because Node.js ignores if statements on strings',
      'Because 169.254 is only used on Windows',
      'Because HTTPS hides the IP address from the OS',
    ],
    correctIndex: 0,
    explanation: 'Validation must inspect the actual resolved IP address right at connection time and disable redirects.',
  },
  {
    id: 'ssrf-q2',
    prompt: 'How does Cloud IMDSv2 help mitigate SSRF credential theft?',
    options: [
      'It disables VPC networking',
      'It requires a PUT request with specific metadata TTL headers to mint a session token before reading credentials',
      'It stores credentials in CSS files',
      'It hashes URLs with MD5',
    ],
    correctIndex: 1,
    explanation: 'Most SSRF vectors only issue simple GET requests or cannot control custom PUT headers needed by IMDSv2.',
  },
];
