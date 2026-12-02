import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const SOFTWARE_SUPPLY_CHAIN_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'The Factory That Forgot to Check Ingredient Labels',
  simpleAnalogy:
    'Imagine a bakery that makes healthy cookies, but one day someone swaps a bag of sugar at the delivery warehouse with salt. Because the kitchen doesn’t check the seal on the bag, every cookie baked that day tastes bad!',
  simpleTakeaway:
    'Software is built from many outside ingredients (packages). Always check seals, signatures, and ingredient lists (SBOM) before baking your app.',
  technicalSummary:
    'A03:2025 Software Supply Chain Failures occur when adversaries compromise upstream registries, hijack maintainer accounts, typosquat package names, or tamper with CI/CD pipelines to inject malicious code into legitimate builds.',
  technicalMechanics: [
    'Typosquatting and Dependency Confusion trick package managers into downloading look-alike or higher-version public packages.',
    'Unpinned semver ranges (`^1.4.0`) + `npm install` execute malicious `postinstall` scripts automatically.',
    'Compromised dependencies inherit full runtime privileges inside the deployed application server.',
  ],
  developerDetection: [
    'Scan lockfiles and generated CycloneDX/SPDX SBOMs against vulnerability feeds in CI.',
    'Verify artifact digital signatures (Sigstore/Cosign) and SLSA build provenance.',
  ],
  developerPrevention: [
    'Commit lockfiles, use `npm ci --ignore-scripts`, and pin exact verified hashes.',
    'Enforce private registry allowlists, ephemeral CI runners, and maintainer MFA.',
  ],
};

export const SOFTWARE_SUPPLY_CHAIN_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'ssc-vuln-ci',
    label: 'Vulnerable: Unverified CI Install',
    mode: 'vulnerable',
    actionId: 'show-infection',
    defaultInput: 'pkg@^1.4.0',
    queryTemplate: 'npm install {{INPUT}} --ignore-lockfile (no signature or SBOM check)',
    lines: [
      {
        lineNumber: 1,
        code: '"dependencies": { "pkg": "^1.4.0" } // Unpinned range allows 1.4.3',
        seekSec: 0.8,
        actionId: 'simulate-compromise',
        highlightObjects: ['Developer_Workstation', 'Compromised_Dependency'],
        variableState: { declaredRange: '^1.4.0', registryLatest: '1.4.3 (compromised)' },
        explanation: 'Caret range ^1.4.0 automatically resolves to the newly poisoned 1.4.3 release.',
      },
      {
        lineNumber: 2,
        code: 'run: npm install # No lockfile enforcement (npm ci skipped)',
        seekSec: 2.2,
        actionId: 'show-infection',
        highlightObjects: ['Package_Registry', 'CI_CD_Pipeline', 'Compromised_Dependency'],
        variableState: { integrityCheck: 'DISABLED', resolvedPkg: 'Compromised_Dependency' },
        explanation: 'CI_CD_Pipeline pulls Compromised_Dependency without validating SHA-512 integrity.',
      },
      {
        lineNumber: 3,
        code: 'run: docker build -t app:prod . # Bundles malicious postinstall script',
        seekSec: 5.8,
        actionId: 'show-infection',
        highlightObjects: ['Build_Server', 'Security_Verification_System'],
        variableState: { sbomVerified: 'false', sigCheck: 'SKIPPED' },
        explanation: 'Build_Server packages the compromised dependency into the production image.',
      },
      {
        lineNumber: 4,
        code: 'deploy: app:prod -> Application_Server # Payload executes at runtime',
        seekSec: 4.5,
        actionId: 'show-impact',
        highlightObjects: ['Application_Server', 'Malicious_Payload'],
        variableState: { runtimeStatus: 'COMPROMISED', payloadActive: 'true (simulated)' },
        explanation: 'Malicious_Payload executes inside Application_Server with production secrets access.',
      },
    ],
  },
  {
    id: 'ssc-fixed-ci',
    label: 'Secured: Lockfile + Sigstore + SBOM',
    mode: 'fixed',
    actionId: 'secure-pipeline',
    defaultInput: 'pkg@1.4.2 (sha512-9f4a...)',
    queryTemplate: 'npm ci --ignore-scripts && cosign verify && sbom-policy check {{INPUT}}',
    lines: [
      {
        lineNumber: 1,
        code: 'run: npm ci --ignore-scripts # Enforces exact pinned lockfile hashes',
        seekSec: 1.2,
        actionId: 'secure-pipeline',
        highlightObjects: ['Security_Verification_System', 'Trusted_Dependency'],
        variableState: { lockfilePin: '1.4.2', postinstallScripts: 'BLOCKED' },
        explanation: 'Pinned lockfile prevents silent upgrade to 1.4.3 and blocks lifecycle scripts.',
      },
      {
        lineNumber: 2,
        code: 'run: cosign verify-blob --signature pkg.sig pkg-1.4.3.tgz',
        seekSec: 3.1,
        actionId: 'secure-pipeline',
        highlightObjects: ['Security_Verification_System', 'Compromised_Dependency'],
        variableState: { signatureStatus: 'INVALID / UNTRUSTED', action: 'REJECT & QUARANTINE' },
        explanation: 'Digital signature verification rejects Compromised_Dependency immediately.',
      },
      {
        lineNumber: 3,
        code: 'run: syft . -o cyclonedx-json > sbom.json && grype sbom:sbom.json',
        seekSec: 5.2,
        actionId: 'secure-pipeline',
        highlightObjects: ['Security_Verification_System', 'Trusted_Dependency'],
        variableState: { sbomFormat: 'CycloneDX', verifiedPkg: 'pkg@1.4.2' },
        explanation: 'SBOM inventory confirms only attested, vulnerability-free dependencies enter Build_Server.',
      },
      {
        lineNumber: 4,
        code: 'deploy: signed-artifact -> Application_Server # Clean provenance',
        seekSec: 6.8,
        actionId: 'secure-pipeline',
        highlightObjects: ['Build_Server', 'Application_Server'],
        variableState: { slsaLevel: 'Verified', runtimeStatus: 'SECURE' },
        explanation: 'Verified artifact deploys cleanly to Application_Server.',
      },
    ],
  },
];

export const SOFTWARE_SUPPLY_CHAIN_SECTIONS: EducationalSection[] = [
  {
    id: 'ssc-intro',
    stepNumber: 1,
    title: 'What Is Software Supply Chain Security?',
    subtitle: 'Distinguishing supply chain failures from ordinary app bugs',
    summary:
      'Modern applications ship with hundreds of open-source libraries, build plugins, and container images. A supply chain failure compromises the tools, registries, or dependencies used to build and ship software—rather than exploiting a bug in your own business logic.',
    keyPoints: [
      {
        heading: 'Supply Chain vs. Ordinary App Vulnerabilities',
        detail:
          'SQL Injection or Broken Access Control exist in code you wrote. Supply chain failures inherit malicious code or tampered artifacts from external packages, build runners, or update channels.',
      },
      {
        heading: 'Third-Party & Transitive Dependency Risk',
        detail:
          'Installing one top-level package can pull dozens of transitive sub-dependencies, each capable of running code during install (`postinstall`) or at runtime.',
      },
    ],
    linkedActionId: 'normal-install',
  },
  {
    id: 'ssc-vectors',
    stepNumber: 2,
    title: 'Upstream Compromise, Confusion & Typosquatting',
    subtitle: 'How malicious packages enter registries',
    summary:
      'Attackers target the weakest link between package authors and consumers—hijacking maintainer accounts, publishing look-alike package names, or exploiting private/public registry resolution.',
    keyPoints: [
      {
        heading: 'Package Registry Compromise & Malicious Updates',
        detail:
          'Stolen maintainer npm/PyPI tokens allow attackers to publish a poisoned minor/patch update (`1.4.3`) under a legitimate package name.',
      },
      {
        heading: 'Typosquatting',
        detail:
          'Publishing packages with names nearly identical to popular libraries (e.g., `lodahs` instead of `lodash`) to catch developer typos.',
      },
      {
        heading: 'Dependency Confusion',
        detail:
          'Registering an internal company package name on a public registry with a higher version number so build tools pull the public malicious package instead of the private one.',
      },
    ],
    linkedActionId: 'simulate-compromise',
  },
  {
    id: 'ssc-pipeline',
    stepNumber: 3,
    title: 'Compromised Build Pipelines & Runtime Impact',
    subtitle: 'From CI/CD runner to production execution',
    summary:
      'When CI/CD pipelines install unpinned dependencies without cryptographic verification, compromised packages are silently compiled into signed production releases.',
    keyPoints: [
      {
        heading: 'Compromised Build Servers & CI/CD',
        detail:
          'Insecure runners with overly broad secrets can leak signing keys, cloud tokens, or inject backdoors during compilation even if source code in Git is clean.',
      },
      {
        heading: 'Production Code Execution',
        detail:
          'Once deployed to Application_Server, malicious dependency code runs with the full privileges of the application—exfiltrating environment secrets or opening backdoors.',
      },
    ],
    linkedActionId: 'show-impact',
  },
  {
    id: 'ssc-defense',
    stepNumber: 4,
    title: 'Supply Chain Defense & Provenance',
    subtitle: 'Integrity, signatures, SBOMs, and hardened CI/CD',
    summary:
      'Defending the supply chain requires verifying what enters the build, how it was produced, and maintaining a complete inventory of every component.',
    keyPoints: [
      {
        heading: 'Integrity Verification & Pinned Lockfiles',
        detail:
          'Commit lockfiles (`package-lock.json`), run `npm ci` with `--ignore-scripts`, and enforce cryptographic SHA-256/SHA-512 checksums.',
      },
      {
        heading: 'Digital Signatures & Build Provenance',
        detail:
          'Verify package and container signatures (e.g., Sigstore/Cosign) and SLSA provenance attestations before promoting artifacts.',
      },
      {
        heading: 'Software Bill of Materials (SBOM)',
        detail:
          'Generate machine-readable SBOMs (CycloneDX / SPDX) in CI to track every direct and transitive dependency and respond rapidly to newly disclosed CVEs.',
      },
      {
        heading: 'Secure CI/CD Practices',
        detail:
          'Use ephemeral build runners, least-privilege OIDC tokens instead of static secrets, private registry proxies/allowlists, and MFA for all maintainers.',
      },
    ],
    linkedActionId: 'secure-pipeline',
  },
];

export const SOFTWARE_SUPPLY_CHAIN_CODE: CodeComparisonBlock = {
  title: 'CI/CD Pipeline Supply Chain Hardening',
  language: 'yaml',
  vulnerableTitle: 'Vulnerable: Unpinned Dependencies & Unchecked Build',
  vulnerableCode: `- name: Install & Build
  run: |
    npm install          # Ignores lockfile & runs postinstall scripts
    npm run build        # No signature, checksum, or SBOM verification`,
  fixedTitle: 'Secured: Pinned Lockfile + Cosign Signature + SBOM Gate',
  fixedCode: `- name: Verify & Build Artifact
  run: |
    npm ci --ignore-scripts
    cosign verify-blob --signature release.sig artifact.tgz
    syft . -o cyclonedx-json > sbom.json`,
};

export const SOFTWARE_SUPPLY_CHAIN_QUIZ: QuizQuestion[] = [
  {
    id: 'ssc-q1',
    prompt:
      'An attacker registers a company’s internal package name (`@corp/auth-utils`) on the public npm registry with version `99.0.0`, causing the CI build to pull it instead of the private registry. What attack is this?',
    options: [
      'SQL Injection',
      'Dependency Confusion',
      'Cross-Site Request Forgery',
      'Directory Traversal',
    ],
    correctIndex: 1,
    explanation:
      'Dependency Confusion tricks package managers into resolving an internal package name from a public registry when a higher version exists publicly.',
  },
  {
    id: 'ssc-q2',
    prompt: 'What is the primary purpose of generating an SBOM (Software Bill of Materials) in CI/CD?',
    options: [
      'To encrypt HTTP traffic between browser and server',
      'To provide a complete, verifiable inventory of all direct and transitive components in a build',
      'To replace database authentication',
      'To minify JavaScript bundles',
    ],
    correctIndex: 1,
    explanation:
      'An SBOM (e.g., SPDX or CycloneDX) records every component, version, and origin inside an artifact for policy gating and rapid vulnerability tracking.',
  },
];
