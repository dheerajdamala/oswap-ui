import type { ModuleActionSpec } from '../types';

export const SOFTWARE_SUPPLY_CHAIN_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-install',
    label: 'Normal Installation',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Dependency_Installation',
    description:
      'Developer commits code, installs a trusted dependency from Package_Registry, builds, and deploys cleanly.',
    tone: 'cyan',
    sceneSectionId: 'ssc-intro',
  },
  {
    id: 'simulate-compromise',
    label: 'Simulate Compromise',
    shortLabel: 'Compromise',
    expectedClipName: 'Package_Compromise',
    description:
      'Adversary compromises an upstream package release or typosquats a dependency name with hidden malicious code.',
    tone: 'amber',
    sceneSectionId: 'ssc-vectors',
  },
  {
    id: 'show-infection',
    label: 'Show Infection',
    shortLabel: 'Infection',
    expectedClipName: 'Malicious_Dependency_Installation',
    description:
      'CI/CD pipeline installs the compromised dependency without integrity or provenance verification.',
    tone: 'amber',
    sceneSectionId: 'ssc-pipeline',
  },
  {
    id: 'show-impact',
    label: 'Show Impact',
    shortLabel: 'Impact',
    expectedClipName: 'Malicious_Code_Execution',
    description:
      'Build_Server bundles the poisoned package into Application_Server where the simulated payload activates.',
    tone: 'red',
    sceneSectionId: 'ssc-pipeline',
  },
  {
    id: 'secure-pipeline',
    label: 'Secure the Pipeline',
    shortLabel: 'Secure',
    expectedClipName: 'Supply_Chain_Defense',
    description:
      'Security_Verification_System validates checksums, digital signatures, and SBOM, rejecting the compromised package.',
    tone: 'emerald',
    sceneSectionId: 'ssc-defense',
  },
];
