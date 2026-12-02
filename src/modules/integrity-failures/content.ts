import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const INTEGRITY_FAILURES_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'The Wax Seal on Every Parcel',
  simpleAnalogy:
    'If a mailroom opens any box whose tape was swapped along the road without checking for an unforgeable wax seal, a sneaky prankster can swap the contents for a "Make Me Boss" slip.',
  simpleTakeaway:
    'Never load auto-updates, CI artifacts, or serialized cookies/objects without verifying their cryptographic signature or HMAC first.',
  technicalSummary:
    'A08:2025 Software or Data Integrity Failures occur when software updates, CI/CD outputs, CDN assets, or serialized application state are consumed without cryptographic integrity/signature verification.',
  technicalMechanics: [
    'Unsigned auto-updaters or unpinned CDN scripts allow MITM/tamper injection.',
    'Insecure deserialization (`pickle`, `yaml.load`, unverified serialized objects/JWT `alg:none`) lets attackers forge `isAdmin: true` or execute gadgets.',
    'Distinction from A03 (Supply Chain): A03 covers upstream packages/build systems; A08 covers trusting runtime updates, artifacts, and serialized data without cryptographic integrity verification.',
  ],
  developerDetection: [
    'Search for unsigned binary/script downloads, missing Subresource Integrity (SRI), and `deserialize()` / `unserialize()` on untrusted cookies or payloads.',
    'Ensure JWT/session cookies reject `alg: none` and validate signatures via `timingSafeEqual`.',
  ],
  developerPrevention: [
    'Verify Ed25519/RSA signatures on all updates and build artifacts and add SRI hashes on external scripts.',
    'Use plain JSON + strict schemas + HMAC-SHA256 instead of unsafe binary/object deserialization.',
  ],
};

export const INTEGRITY_FAILURES_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'int-vuln',
    label: 'Vulnerable: Unverified Deserialization',
    mode: 'vulnerable',
    actionId: 'insecure-deser',
    defaultInput: '{"user":"attacker","isAdmin":true}',
    queryTemplate: 'cookie=base64({{INPUT}}) -> JSON.parse / deserialize() WITHOUT HMAC!',
    lines: [
      {
        lineNumber: 1,
        code: 'const raw = Buffer.from(req.cookies.state, "base64").toString();',
        seekSec: 2.0,
        actionId: 'mitm-tamper',
        highlightObjects: ['MITM_Tamper_Booth', 'Tampered_Object'],
        variableState: { signatureCheck: 'NONE', tampered: 'TRUE' },
        explanation: 'MITM_Tamper_Booth forges Tampered_Object easily because Base64 is encoding, not integrity.',
      },
      {
        lineNumber: 2,
        code: 'const session = unsafeDeserialize(raw); // Trusts forged isAdmin=true!',
        seekSec: 4.5,
        actionId: 'insecure-deser',
        highlightObjects: ['App_Deserializer', 'Admin_State_Vault'],
        variableState: { isAdmin: 'true (FORGED!)' },
        explanation: 'App_Deserializer unpacks forged data blindly and flips Admin_State_Vault.',
      },
    ],
  },
  {
    id: 'int-fixed',
    label: 'Fixed: HMAC-SHA256 / Ed25519 Verified',
    mode: 'fixed',
    actionId: 'sig-verify-fix',
    defaultInput: '{"user":"attacker","isAdmin":true}',
    queryTemplate: 'verifyHmac(state, sig) && JSON.parse(...) // Fails BAD SIGNATURE',
    lines: [
      {
        lineNumber: 1,
        code: 'if (!crypto.timingSafeEqual(sig, expectedHmac(raw))) return res.status(403).end();',
        seekSec: 2.8,
        actionId: 'sig-verify-fix',
        highlightObjects: ['Signature_Verifier', 'Integrity_Shield_Dome'],
        variableState: { integrity: 'HMAC-SHA256 + timingSafeEqual' },
        explanation: 'Integrity_Shield_Dome rejects any object whose signature fails.',
      },
      {
        lineNumber: 2,
        code: '// Tampered_Object blocked cleanly; only Signed_Data_Bundle passes',
        seekSec: 2.2,
        actionId: 'verify-integrity',
        highlightObjects: ['Tampered_Object', 'Signed_Data_Bundle'],
        variableState: { tamperedResult: '403 BAD SIGNATURE' },
        explanation: 'Forged payloads bounce away while signed bundles succeed.',
      },
    ],
  },
];

export const INTEGRITY_FAILURES_SECTIONS: EducationalSection[] = [
  {
    id: 'int-intro',
    stepNumber: 1,
    title: 'Trusting Updates & Serialized Data',
    subtitle: 'Encoding is not integrity',
    summary: 'Base64 or gzip protects nothing against tampering—only cryptographic signatures prove data wasn’t altered.',
    keyPoints: [{ heading: 'A08 vs A03', detail: 'A03 secures upstream dependencies/CI; A08 secures runtime update, artifact, and data integrity.' }],
    linkedActionId: 'signed-update',
  },
  {
    id: 'int-vectors',
    stepNumber: 2,
    title: 'MITM Swaps & Unsafe Deserialization',
    subtitle: 'How altered cookies and updates hijack apps',
    summary: 'Deserializing untrusted objects lets attackers modify privileges or invoke arbitrary code gadgets.',
    keyPoints: [{ heading: 'Signed Payloads', detail: 'Verify HMAC/Ed25519 before parsing.' }],
    linkedActionId: 'insecure-deser',
  },
  {
    id: 'int-prevention',
    stepNumber: 3,
    title: 'Verification & Safe Data Formats',
    subtitle: 'Signatures, SRI, and JSON schemas',
    summary: 'Always validate digital signatures on binaries/updates and replace unsafe deserializers with signed JSON.',
    keyPoints: [{ heading: 'Timing-Safe Checks', detail: 'Use constant-time comparison (`timingSafeEqual`).' }],
    linkedActionId: 'sig-verify-fix',
  },
];

export const INTEGRITY_FAILURES_CODE: CodeComparisonBlock = {
  title: 'Unsigned State Cookie vs HMAC-Verified JSON',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (Base64 Only — Anyone Can Edit)',
  vulnerableCode: `const data = JSON.parse(Buffer.from(req.cookies.state, 'base64').toString());
if (data.isAdmin) grantAdminPanel();`,
  fixedTitle: 'Secure (HMAC-SHA256 Verified Before Parse)',
  fixedCode: `const [payload, sig] = req.cookies.state.split('.');
const expected = crypto.createHmac('sha256', SECRET).update(payload).digest('hex');
if (!crypto.timingSafeEqual(Buffer.from(sig), Buffer.from(expected))) return res.status(403).end();`,
};

export const INTEGRITY_FAILURES_QUIZ: QuizQuestion[] = [
  {
    id: 'q-int-1',
    prompt: 'Why is Base64-encoding a session object in a cookie NOT safe against tampering?',
    options: [
      'Anyone can decode Base64, edit `isAdmin: true`, and re-encode it—you must verify a cryptographic signature or HMAC first',
      'Base64 cannot encode booleans',
      'Browsers delete Base64 automatically',
      'HMAC runs only in Python',
    ],
    correctIndex: 0,
    explanation: 'Encoding ensures readability, whereas HMAC or asymmetric signatures guarantee integrity and authenticity.',
  },
];
