import type { VulnerabilityModuleConfig } from '../types';
import { SSRF_ACTIONS } from './animationMapping';
import { SSRF_CODE_COMPARISON, SSRF_CODE_PRESETS, SSRF_QUIZ, SSRF_SECTIONS, SSRF_THREE_LEVEL } from './content';
import { SSRF_TIMELINE } from './timeline';

export const ssrfModule: VulnerabilityModuleConfig = {
  id: 'ssrf',
  owaspCode: 'SSRF-13 · A01',
  title: 'Server-Side Request Forgery (SSRF)',
  tagline: 'Coercing backend servers into calling internal or metadata endpoints',
  description:
    'Visualize how a server-side URL fetcher is hijacked to query internal cloud metadata (`169.254.169.254`), leak IAM role credentials, and get stopped by DNS-pinned CIDR egress filtering.',
  defaultGlbPath: '/models/ssrf.glb',
  expectedObjects: [
    { objectName: 'External_User', displayName: 'External User', role: 'Normal Caller', tier: 'Client', accent: 'cyan', relevance: 'Provides legitimate public HTTPS image URL.', securityNotes: [] },
    { objectName: 'SSRF_Attacker', displayName: 'SSRF Attacker', role: 'Internal Pivot Threat', tier: 'Client', accent: 'red', relevance: 'Injects `http://169.254.169.254/...` target URL.', securityNotes: [] },
    { objectName: 'Web_Webhook_Server', displayName: 'Webhook / Avatar API', role: 'Application Entry', tier: 'Application', accent: 'blue', relevance: 'Accepts external URL strings from users.', securityNotes: [] },
    { objectName: 'Fetch_Worker_Engine', displayName: 'HTTP Fetch Worker', role: 'Outbound Requestor', tier: 'Application', accent: 'amber', relevance: 'Executes outbound TCP/HTTP calls inside trusted VPC.', securityNotes: [] },
    { objectName: 'Egress_Firewall_Gate', displayName: 'Egress CIDR Guard', role: 'SSRF Protection Layer', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Blocks private, loopback, and link-local IP CIDRs.', securityNotes: [] },
    { objectName: 'Cloud_Metadata_Service', displayName: 'Cloud Metadata (169.254)', role: 'Internal Instance Service', tier: 'Access Gate', accent: 'amber', relevance: 'Exposes instance IAM credentials to local hosts.', securityNotes: [] },
    { objectName: 'Internal_Admin_Vault', displayName: 'Internal Cloud Vault', role: 'Protected Backend', tier: 'Data', accent: 'cyan', relevance: 'Contains IAM role keys and internal secrets.', securityNotes: [] },
    { objectName: 'URL_Fetch_Payload', displayName: 'URL Fetch Request', role: 'Outbound Request Token', tier: 'Transport', accent: 'cyan', relevance: 'Carries target URL across trust boundaries.', securityNotes: [] },
    { objectName: 'IAM_Secret_Leak', displayName: 'IAM Credential Leak', role: 'Exfiltrated Key Token', tier: 'Transport', accent: 'red', relevance: 'Leaked temporary access credentials returned to attacker.', securityNotes: [] },
  ],
  actions: SSRF_ACTIONS,
  timelineEvents: SSRF_TIMELINE,
  educationalSections: SSRF_SECTIONS,
  threeLevelGuide: SSRF_THREE_LEVEL,
  codeComparison: SSRF_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'egress', label: 'Worker & Egress Guard', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'imds', label: 'Metadata & Vault', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: SSRF_QUIZ,
  inSceneHotspots: [
    { id: 'hs-ssrf-norm', objectName: 'External_User', offset: [0, 2.6, 0], label: 'Public Fetch', tone: 'cyan', actionId: 'normal-webhook-fetch' },
    { id: 'hs-ssrf-atk', objectName: 'SSRF_Attacker', offset: [0, 2.6, 0], label: 'Pivot 169.254', tone: 'red', actionId: 'ssrf-metadata-pivot' },
    { id: 'hs-ssrf-wrk', objectName: 'Fetch_Worker_Engine', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-ssrf-fix', objectName: 'Egress_Firewall_Gate', offset: [0, 2.5, 0], label: 'CIDR Guard', tone: 'emerald', actionId: 'fix-egress-allowlist' },
  ],
  codeExecutionPresets: SSRF_CODE_PRESETS,
};
