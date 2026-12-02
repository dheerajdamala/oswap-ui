import type { TimelineEvent } from '../types';

export const SOFTWARE_SUPPLY_CHAIN_TIMELINE: TimelineEvent[] = [
  // 1. Normal_Dependency_Installation
  {
    id: 'ssc-norm-1',
    actionId: 'normal-install',
    timestampSec: 0.0,
    endTimestampSec: 2.2,
    title: 'Developer Pushes Code & Lockfile',
    caption:
      'Developer_Workstation commits application code referencing pkg@1.4.2 in Source_Repository.',
    highlightObjects: ['Developer_Workstation', 'Source_Repository'],
    httpRequest: {
      method: 'GIT',
      endpoint: 'push origin main (pkg@1.4.2)',
      actor: 'Developer',
      sessionUser: 'sha256:9f4a...verified',
      status: 'COMMITTED',
      statusTone: 'ok',
    },
  },
  {
    id: 'ssc-norm-2',
    actionId: 'normal-install',
    timestampSec: 2.2,
    endTimestampSec: 4.8,
    title: 'Trusted Package Flows Through Pipeline',
    caption:
      'Package_Registry delivers Trusted_Dependency through CI_CD_Pipeline into Build_Server.',
    highlightObjects: ['Package_Registry', 'Trusted_Dependency', 'CI_CD_Pipeline'],
  },
  {
    id: 'ssc-norm-3',
    actionId: 'normal-install',
    timestampSec: 4.8,
    endTimestampSec: 7.5,
    title: 'Clean Build & Production Deployment',
    caption:
      'Build_Server compiles the release bundle and deploys safely to Application_Server.',
    highlightObjects: ['Build_Server', 'Application_Server'],
    httpRequest: {
      method: 'DEPLOY',
      endpoint: 'prod/app-v2.4.1',
      actor: 'Build_Server',
      sessionUser: 'Trusted Artifact',
      status: '200 DEPLOYED',
      statusTone: 'ok',
    },
  },

  // 2. Package_Compromise
  {
    id: 'ssc-comp-1',
    actionId: 'simulate-compromise',
    timestampSec: 0.0,
    endTimestampSec: 3.2,
    title: 'Upstream Package Tampered',
    caption:
      'Malicious_Payload is injected into Compromised_Dependency (via hijacked maintainer token, typosquatting, or dependency confusion).',
    highlightObjects: ['Compromised_Dependency', 'Malicious_Payload'],
    httpRequest: {
      method: 'PUBLISH',
      endpoint: 'registry/pkg@1.4.3',
      actor: 'Compromised Maintainer',
      sessionUser: 'postinstall hook added',
      status: 'TAMPERED',
      statusTone: 'warn',
    },
  },
  {
    id: 'ssc-comp-2',
    actionId: 'simulate-compromise',
    timestampSec: 3.2,
    endTimestampSec: 7.5,
    title: 'Poisoned Release Published to Registry',
    caption:
      'Package_Registry now hosts Compromised_Dependency alongside legitimate packages without provenance alerts.',
    highlightObjects: ['Package_Registry', 'Compromised_Dependency'],
  },

  // 3. Malicious_Dependency_Installation
  {
    id: 'ssc-inf-1',
    actionId: 'show-infection',
    timestampSec: 0.0,
    endTimestampSec: 3.2,
    title: 'Unpinned Dependency Pulls Compromised Version',
    caption:
      'CI_CD_Pipeline runs install using semver ^1.4.0 instead of a pinned lockfile, selecting Compromised_Dependency.',
    highlightObjects: ['Package_Registry', 'Compromised_Dependency', 'CI_CD_Pipeline'],
    httpRequest: {
      method: 'INSTALL',
      endpoint: 'npm install pkg@^1.4.0',
      actor: 'CI_CD_Pipeline',
      sessionUser: 'Resolved -> 1.4.3 (unverified)',
      status: 'INFECTED',
      statusTone: 'warn',
    },
  },
  {
    id: 'ssc-inf-2',
    actionId: 'show-infection',
    timestampSec: 3.2,
    endTimestampSec: 7.5,
    title: 'Build Server Bundles Malicious Code',
    caption:
      'Security_Verification_System is bypassed; Build_Server packages Malicious_Payload straight into the production artifact.',
    highlightObjects: ['Security_Verification_System', 'Build_Server', 'Compromised_Dependency'],
  },

  // 4. Malicious_Code_Execution
  {
    id: 'ssc-imp-1',
    actionId: 'show-impact',
    timestampSec: 0.0,
    endTimestampSec: 2.8,
    title: 'Poisoned Artifact Deployed to Production',
    caption:
      'Application_Server receives the signed-off build artifact carrying the hidden Malicious_Payload.',
    highlightObjects: ['Build_Server', 'Application_Server'],
  },
  {
    id: 'ssc-imp-2',
    actionId: 'show-impact',
    timestampSec: 2.8,
    endTimestampSec: 7.5,
    title: 'Simulated Payload Executes in Runtime',
    caption:
      'Malicious_Payload activates inside Application_Server with full runtime environment access (simulated secret exfiltration alert).',
    highlightObjects: ['Application_Server', 'Malicious_Payload'],
    httpRequest: {
      method: 'RUNTIME',
      endpoint: 'env.DB_SECRET -> external',
      actor: 'Malicious_Payload',
      sessionUser: 'Full App Privilege',
      status: 'COMPROMISED',
      statusTone: 'danger',
    },
  },

  // 5. Supply_Chain_Defense
  {
    id: 'ssc-def-1',
    actionId: 'secure-pipeline',
    timestampSec: 0.0,
    endTimestampSec: 2.4,
    title: 'SBOM & Digital Signature Verification Enabled',
    caption:
      'Security_Verification_System enforces lockfile integrity hashes, Cosign digital signatures, and SBOM policy.',
    highlightObjects: ['Security_Verification_System'],
    httpRequest: {
      method: 'VERIFY',
      endpoint: 'cosign verify + sbom check',
      actor: 'Security_Verification_System',
      sessionUser: 'SLSA Provenance Required',
      status: 'POLICY ACTIVE',
      statusTone: 'ok',
    },
  },
  {
    id: 'ssc-def-2',
    actionId: 'secure-pipeline',
    timestampSec: 2.4,
    endTimestampSec: 5.0,
    title: 'Compromised Package Rejected & Quarantined',
    caption:
      'Compromised_Dependency fails SHA-256 checksum and signature verification at Security_Verification_System and is blocked.',
    highlightObjects: ['Security_Verification_System', 'Compromised_Dependency'],
    httpRequest: {
      method: 'GATE',
      endpoint: 'pkg@1.4.3 (missing sig)',
      actor: 'Security_Verification_System',
      sessionUser: 'Hash & Signature Mismatch',
      status: 'BLOCKED',
      statusTone: 'blocked',
    },
  },
  {
    id: 'ssc-def-3',
    actionId: 'secure-pipeline',
    timestampSec: 5.0,
    endTimestampSec: 7.5,
    title: 'Verified Trusted Dependency Deployed',
    caption:
      'Pinned & signed Trusted_Dependency (pkg@1.4.2) passes SBOM attestation and deploys safely to Application_Server.',
    highlightObjects: ['Trusted_Dependency', 'Build_Server', 'Application_Server'],
  },
];
