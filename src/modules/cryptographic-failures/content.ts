import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const CRYPTOGRAPHIC_FAILURES_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'Sending Postcards vs Locked Metal Safes',
  simpleAnalogy:
    'Writing your credit card number on an open postcard (HTTP / plaintext) means anyone handling the mail can read it. Putting it inside a tamper-proof locked safe with TLS 1.3 and AES-256-GCM keeps only scrambled noise visible to snoops.',
  simpleTakeaway:
    'Never send or store secrets without strong modern encryption and proper password hashing.',
  technicalSummary:
    'A04:2025 Cryptographic Failures encompass missing TLS in transit, plaintext or deprecated algorithms (MD5, SHA-1, AES-ECB, RC4) at rest, weak randomness, and improper key lifecycle management.',
  technicalMechanics: [
    'Unencrypted HTTP exposes credentials, tokens, and PII to passive Wi-Fi/ISP sniffing.',
    'Fast unsalted hashes (MD5/SHA-1) fall to GPU cracking and rainbow tables in milliseconds.',
    'ECB cipher mode preserves block patterns and lacks integrity authentication.',
  ],
  developerDetection: [
    'Audit URLs for `http://`, missing HSTS headers, and weak TLS 1.0/1.1 cipher suites.',
    'Search codebase for `createHash("md5")`, `sha1`, `des`, or `aes-128-ecb`.',
  ],
  developerPrevention: [
    'Enforce HTTPS + TLS 1.3 everywhere with HSTS.',
    'Use Argon2id (or bcrypt/scrypt) for passwords and AES-256-GCM / ChaCha20-Poly1305 for data with KMS-managed keys.',
  ],
};

export const CRYPTOGRAPHIC_FAILURES_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'crypto-vuln',
    label: 'Vulnerable: Unsalted MD5 & HTTP',
    mode: 'vulnerable',
    actionId: 'weak-cipher',
    defaultInput: 'password123',
    queryTemplate: 'POST http://api.bank/pay -> hash=MD5("{{INPUT}}") (No Salt, No TLS)',
    lines: [
      {
        lineNumber: 1,
        code: 'const transport = "http://api.bank/pay"; // Plaintext channel',
        seekSec: 2.0,
        actionId: 'plaintext-transit',
        highlightObjects: ['Sender_Alice', 'Plaintext_Message', 'TLS_Tunnel_Bridge'],
        variableState: { protocol: 'http', tls: 'DISABLED' },
        explanation: 'Data crosses TLS_Tunnel_Bridge readable to Attacker_Eavesdropper.',
      },
      {
        lineNumber: 2,
        code: 'const digest = crypto.createHash("md5").update(password).digest("hex");',
        seekSec: 2.8,
        actionId: 'weak-cipher',
        highlightObjects: ['Cipher_Engine_Weak', 'Secret_Database'],
        variableState: { algorithm: 'MD5', salt: 'NONE' },
        explanation: 'Cipher_Engine_Weak computes fast unsalted MD5 vulnerable to instant cracking.',
      },
    ],
  },
  {
    id: 'crypto-fixed',
    label: 'Fixed: TLS 1.3 + AES-GCM + Argon2id',
    mode: 'fixed',
    actionId: 'enable-tls-aes',
    defaultInput: 'password123',
    queryTemplate: 'POST https://api.bank/pay -> AES-256-GCM + Argon2id("{{INPUT}}")',
    lines: [
      {
        lineNumber: 1,
        code: 'const channel = "https://api.bank/pay"; // TLS 1.3 + HSTS',
        seekSec: 2.5,
        actionId: 'enable-tls-aes',
        highlightObjects: ['Key_Vault_KMS', 'TLS_Encrypt_Shield'],
        variableState: { protocol: 'TLS 1.3', encryption: 'AES-256-GCM' },
        explanation: 'TLS_Encrypt_Shield seals the entire tunnel and transforms data into Encrypted_Ciphertext.',
      },
      {
        lineNumber: 2,
        code: 'const hash = await argon2.hash(password, { type: argon2.argon2id });',
        seekSec: 5.5,
        actionId: 'verify-encrypted',
        highlightObjects: ['Secret_Database', 'Encrypted_Ciphertext'],
        variableState: { kdf: 'Argon2id', sniffer: 'UNREADABLE' },
        explanation: 'Memory-hard salted Argon2id protects stored passwords inside Secret_Database.',
      },
    ],
  },
];

export const CRYPTOGRAPHIC_FAILURES_SECTIONS: EducationalSection[] = [
  {
    id: 'crypto-intro',
    stepNumber: 1,
    title: 'Plaintext in Transit',
    subtitle: 'Why unencrypted HTTP leaks secrets immediately',
    summary: 'Any secret sent over HTTP or plaintext protocols crosses networks readable by passive listeners.',
    keyPoints: [
      { heading: 'TLS Everywhere', detail: 'Even internal microservices benefit from mTLS/TLS 1.3.' },
    ],
    linkedActionId: 'plaintext-transit',
  },
  {
    id: 'crypto-vectors',
    stepNumber: 2,
    title: 'Weak & Deprecated Ciphers',
    subtitle: 'MD5, SHA-1, and AES-ECB fail modern threat models',
    summary: 'Fast hashes without salts and unauthenticated cipher modes leak patterns and passwords.',
    keyPoints: [
      { heading: 'Authenticated Encryption', detail: 'Prefer AEAD ciphers like AES-GCM or ChaCha20-Poly1305.' },
    ],
    linkedActionId: 'weak-cipher',
  },
  {
    id: 'crypto-prevention',
    stepNumber: 3,
    title: 'Modern Crypto & Key Rotation',
    subtitle: 'Argon2id + TLS 1.3 + KMS',
    summary: 'Separate encryption keys into a KMS/HSM and enforce strong TLS + HSTS across every endpoint.',
    keyPoints: [
      { heading: 'Password Hashing', detail: 'Use Argon2id with per-user cryptographic salts.' },
    ],
    linkedActionId: 'enable-tls-aes',
  },
];

export const CRYPTOGRAPHIC_FAILURES_CODE: CodeComparisonBlock = {
  title: 'Weak Hashing & HTTP vs Argon2id & AES-256-GCM',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (MD5 + Plaintext HTTP)',
  vulnerableCode: `const hash = crypto.createHash('md5').update(password).digest('hex');
await fetch('http://payments.internal/charge', { method: 'POST', body: card });`,
  fixedTitle: 'Secure (Argon2id + AES-256-GCM + TLS 1.3)',
  fixedCode: `const hash = await argon2.hash(password, { type: argon2.argon2id });
const cipher = crypto.createCipheriv('aes-256-gcm', kmsKey, iv);
await fetch('https://payments.internal/charge', { method: 'POST', body: encrypted });`,
};

export const CRYPTOGRAPHIC_FAILURES_QUIZ: QuizQuestion[] = [
  {
    id: 'q-crypto-1',
    prompt: 'Which algorithm is recommended for storing user passwords in Secret_Database?',
    options: ['MD5 without salt', 'AES-128-ECB', 'Argon2id with per-user salt', 'Base64 encoding'],
    correctIndex: 2,
    explanation: 'Argon2id is a memory-hard password hashing function designed to resist GPU cracking.',
  },
];
