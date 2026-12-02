import type { ModuleActionSpec } from '../types';

export const SSRF_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-webhook-fetch',
    label: 'Fetch Public URL',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_External_Fetch',
    description: 'User requests image/webhook from a verified public HTTPS domain.',
    tone: 'cyan',
    sceneSectionId: 'ssrf-intro',
  },
  {
    id: 'ssrf-metadata-pivot',
    label: 'Inject 169.254.169.254',
    shortLabel: 'Pivot IMDS',
    expectedClipName: 'SSRF_Metadata_Pivot',
    description: 'Attacker supplies link-local cloud metadata IP 169.254.169.254 to server fetch.',
    tone: 'amber',
    sceneSectionId: 'ssrf-mechanics',
  },
  {
    id: 'iam-secret-leak',
    label: 'Exfiltrate IAM Creds',
    shortLabel: 'Steal IAM',
    expectedClipName: 'Internal_Secret_Extraction',
    description: 'Fetch worker retrieves internal AWS/GCP IAM role credentials and returns them.',
    tone: 'red',
    sceneSectionId: 'ssrf-impact',
  },
  {
    id: 'fix-egress-allowlist',
    label: 'Block Private CIDRs + IMDSv2',
    shortLabel: 'Fix (Allowlist)',
    expectedClipName: 'Allowlist_Egress_Block_Fix',
    description: 'Egress firewall resolves DNS once, blocks private/link-local CIDRs, enforces IMDSv2.',
    tone: 'emerald',
    sceneSectionId: 'ssrf-prevention',
  },
  {
    id: 'verify-ssrf-blocked',
    label: 'Verify SSRF Blocked',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_SSRF_Blocked',
    description: 'Metadata and internal CIDR fetches are blocked before outbound socket connects.',
    tone: 'blue',
    sceneSectionId: 'ssrf-prevention',
  },
];
