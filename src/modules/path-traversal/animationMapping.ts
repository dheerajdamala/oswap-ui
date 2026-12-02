import type { ModuleActionSpec } from '../types';

export const PATH_TRAVERSAL_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-asset-fetch',
    label: 'Fetch report.pdf',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Asset_Fetch',
    description: 'User requests `report.pdf` cleanly inside `/var/app/uploads/`.',
    tone: 'cyan',
    sceneSectionId: 'pt-intro',
  },
  {
    id: 'dot-dot-slash-escape',
    label: 'Inject ../../etc/passwd',
    shortLabel: 'Traverse ../',
    expectedClipName: 'Dot_Dot_Slash_Escape',
    description: 'Attacker supplies `../../../../etc/passwd`, escaping Public_Uploads_Folder.',
    tone: 'amber',
    sceneSectionId: 'pt-mechanics',
  },
  {
    id: 'system-file-exfil',
    label: 'Exfiltrate Host Secrets',
    shortLabel: 'Steal File',
    expectedClipName: 'System_File_Exfiltration',
    description: 'Static file handler reads OS_Secrets_Directory and streams host config back.',
    tone: 'red',
    sceneSectionId: 'pt-impact',
  },
  {
    id: 'fix-canonical-jail',
    label: 'Canonicalize + Root Jail',
    shortLabel: 'Fix (Jail)',
    expectedClipName: 'Canonical_Path_Jail_Fix',
    description: 'Path canonicalizer resolves `path.resolve()` and asserts `resolved.startsWith(BASE_DIR + sep)`.',
    tone: 'emerald',
    sceneSectionId: 'pt-prevention',
  },
  {
    id: 'verify-traversal-blocked',
    label: 'Verify Traversal Blocked',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_Traversal_Blocked',
    description: 'Escaping path resolves outside BASE_DIR and is rejected with 403 Forbidden.',
    tone: 'blue',
    sceneSectionId: 'pt-prevention',
  },
];
