import type { VulnerabilityModuleConfig } from '../types';
import { SOFTWARE_SUPPLY_CHAIN_ACTIONS } from './animationMapping';
import {
  SOFTWARE_SUPPLY_CHAIN_CODE,
  SOFTWARE_SUPPLY_CHAIN_PRESETS,
  SOFTWARE_SUPPLY_CHAIN_QUIZ,
  SOFTWARE_SUPPLY_CHAIN_SECTIONS,
  SOFTWARE_SUPPLY_CHAIN_THREE_LEVEL,
} from './content';
import { SOFTWARE_SUPPLY_CHAIN_TIMELINE } from './timeline';

export const softwareSupplyChainModule: VulnerabilityModuleConfig = {
  id: 'software-supply-chain',
  owaspCode: 'A03:2025',
  title: 'Software Supply Chain Failures',
  tagline: 'Compromised dependencies, registries, and build pipelines',
  description:
    'Visualize how upstream package compromise, typosquatting, and unverified CI/CD pipelines inject malicious payloads into production—and how lockfile hashes, digital signatures, and SBOM verification stop the attack.',
  defaultGlbPath: '/models/software-supply-chain.glb',
  expectedObjects: [
    {
      objectName: 'Developer_Workstation',
      displayName: 'Developer Workstation',
      role: 'Engineering & Dependency Author',
      tier: 'Client',
      accent: 'cyan',
      relevance:
        'Selects project dependencies in package manifests and pushes commits to Source_Repository.',
      securityNotes: ['Must commit pinned lockfiles and review dependency updates carefully.'],
    },
    {
      objectName: 'Source_Repository',
      displayName: 'Source Code Repository (Git)',
      role: 'Version Control & Lockfile Source',
      tier: 'Application',
      accent: 'cyan',
      relevance: 'Stores source code, manifests, and triggers CI/CD builds on commit.',
      securityNotes: ['Protect branches with signed commits and mandatory code review.'],
    },
    {
      objectName: 'Package_Registry',
      displayName: 'Package Registry',
      role: 'Third-Party Artifact Repository',
      tier: 'Perimeter',
      accent: 'amber',
      relevance:
        'Hosts public/private packages. Compromised maintainer accounts or typosquatted packages enter here.',
      securityNotes: ['Use scoped private registries and registry mirrors with allowlists.'],
    },
    {
      objectName: 'Trusted_Dependency',
      displayName: 'Trusted Dependency (pkg@1.4.2)',
      role: 'Verified Upstream Library',
      tier: 'Transport',
      accent: 'cyan',
      relevance: 'Legitimate dependency with valid SHA checksum, signature, and SBOM entry.',
      securityNotes: ['Pinned exact version matching committed lockfile integrity hash.'],
    },
    {
      objectName: 'Compromised_Dependency',
      displayName: 'Compromised Dependency (pkg@1.4.3*)',
      role: 'Poisoned Package / Typosquat',
      tier: 'Transport',
      accent: 'red',
      relevance:
        'Tampered update or dependency-confusion package carrying hidden malicious install/runtime code.',
      securityNotes: ['Fails signature and integrity verification when Security_Verification_System is active.'],
    },
    {
      objectName: 'CI_CD_Pipeline',
      displayName: 'CI/CD Pipeline',
      role: 'Automated Integration & Delivery',
      tier: 'Access Gate',
      accent: 'amber',
      relevance:
        'Orchestrates dependency installation, testing, and artifact assembly between Git, Registry, and Build_Server.',
      securityNotes: ['Must run with least-privilege ephemeral runners and `--ignore-scripts`.'],
    },
    {
      objectName: 'Security_Verification_System',
      displayName: 'Security Verification Gate (SBOM + Sig)',
      role: 'Integrity, Signature & SBOM Policy Engine',
      tier: 'Identity & Policy',
      accent: 'emerald',
      relevance:
        'Validates SHA checksums, Sigstore/Cosign digital signatures, SLSA provenance, and SBOM rules before build.',
      securityNotes: ['Blocks unsigned or tampered packages prior to compilation.'],
    },
    {
      objectName: 'Build_Server',
      displayName: 'Build Server',
      role: 'Artifact Compiler & Bundler',
      tier: 'Application',
      accent: 'amber',
      relevance:
        'Compiles source code plus installed dependencies into the deployable production artifact.',
      securityNotes: ['Isolate build environments and generate signed SLSA provenance attestations.'],
    },
    {
      objectName: 'Application_Server',
      displayName: 'Application Server',
      role: 'Production Runtime Environment',
      tier: 'Data',
      accent: 'emerald',
      relevance:
        'Executes the deployed artifact. Compromised dependencies inherit full runtime access here.',
      securityNotes: ['Monitor egress traffic and apply runtime least-privilege policies.'],
    },
    {
      objectName: 'Malicious_Payload',
      displayName: 'Malicious Payload (Simulated)',
      role: 'Injected Backdoor / Exfiltrator',
      tier: 'Transport',
      accent: 'red',
      relevance:
        'Isolated demonstration of unauthorized payload execution inside production runtime after supply chain infection.',
      securityNotes: ['Prevented upstream by lockfile pinning, signatures, and SBOM gating.'],
    },
  ],
  actions: SOFTWARE_SUPPLY_CHAIN_ACTIONS,
  timelineEvents: SOFTWARE_SUPPLY_CHAIN_TIMELINE,
  educationalSections: SOFTWARE_SUPPLY_CHAIN_SECTIONS,
  threeLevelGuide: SOFTWARE_SUPPLY_CHAIN_THREE_LEVEL,
  codeComparison: SOFTWARE_SUPPLY_CHAIN_CODE,
  cameraPresets: [
    {
      id: 'overview',
      label: 'Full Pipeline',
      position: [0, 11.4, 18.5],
      target: [0, 1.0, 0.2],
    },
    {
      id: 'registry-gate',
      label: 'Registry & SBOM Gate',
      position: [-0.5, 6.8, 8.2],
      target: [-0.4, 1.4, -1.8],
    },
    {
      id: 'build-prod',
      label: 'Build & Runtime',
      position: [6.4, 6.2, 8.8],
      target: [5.4, 1.2, 2.4],
    },
  ],
  quiz: SOFTWARE_SUPPLY_CHAIN_QUIZ,
  inSceneHotspots: [
    {
      id: 'ssc-hs-norm',
      objectName: 'Developer_Workstation',
      offset: [0, 2.5, 0],
      label: 'Normal Install',
      tone: 'cyan',
      actionId: 'normal-install',
    },
    {
      id: 'ssc-hs-comp',
      objectName: 'Package_Registry',
      offset: [0, 3.0, 0],
      label: 'Compromise',
      tone: 'amber',
      actionId: 'simulate-compromise',
    },
    {
      id: 'ssc-hs-step',
      objectName: 'CI_CD_Pipeline',
      offset: [0, 2.3, 0],
      label: 'Step Pipeline',
      tone: 'blue',
      stepCode: true,
    },
    {
      id: 'ssc-hs-sec',
      objectName: 'Security_Verification_System',
      offset: [0, 3.2, 0],
      label: 'Secure Pipeline',
      tone: 'emerald',
      actionId: 'secure-pipeline',
    },
    {
      id: 'ssc-hs-imp',
      objectName: 'Application_Server',
      offset: [0, 2.9, 0],
      label: 'Show Impact',
      tone: 'red',
      actionId: 'show-impact',
    },
  ],
  codeExecutionPresets: SOFTWARE_SUPPLY_CHAIN_PRESETS,
};
