import type { VulnerabilityModuleConfig } from '../types';
import { PATH_TRAVERSAL_ACTIONS } from './animationMapping';
import {
  PATH_TRAVERSAL_CODE_COMPARISON,
  PATH_TRAVERSAL_CODE_PRESETS,
  PATH_TRAVERSAL_QUIZ,
  PATH_TRAVERSAL_SECTIONS,
  PATH_TRAVERSAL_THREE_LEVEL,
} from './content';
import { PATH_TRAVERSAL_TIMELINE } from './timeline';

export const pathTraversalModule: VulnerabilityModuleConfig = {
  id: 'path-traversal',
  owaspCode: 'PATH-15 · A01',
  title: 'Path Traversal (Directory Escape)',
  tagline: 'Breaking out of web roots with ../ to read arbitrary host files',
  description:
    'Follow how `../../../../etc/passwd` escapes a public uploads directory via unchecked `path.join()`, leaks host credentials, and gets contained by canonical path resolution + directory prefix jailing.',
  defaultGlbPath: '/models/path-traversal.glb',
  expectedObjects: [
    { objectName: 'Normal_Reader', displayName: 'Legitimate Reader', role: 'Asset Downloader', tier: 'Client', accent: 'cyan', relevance: 'Requests valid files inside `/uploads/`.', securityNotes: [] },
    { objectName: 'Traversal_Attacker', displayName: 'Traversal Attacker', role: 'Directory Escaper', tier: 'Client', accent: 'red', relevance: 'Injects `../../../../etc/passwd`.', securityNotes: [] },
    { objectName: 'Static_File_Server', displayName: 'Download Endpoint', role: 'File API Handler', tier: 'Application', accent: 'blue', relevance: 'Receives `?file=...` query parameter.', securityNotes: [] },
    { objectName: 'Path_Resolver_Engine', displayName: 'OS Path Resolver', role: 'Directory Walker', tier: 'Access Gate', accent: 'amber', relevance: 'Normalizes `..` parent links.', securityNotes: [] },
    { objectName: 'Public_Uploads_Folder', displayName: 'Public Uploads Jail', role: 'Allowed Base Directory', tier: 'Data', accent: 'cyan', relevance: 'Intended boundary (`/var/app/uploads/`).', securityNotes: [] },
    { objectName: 'OS_Secrets_Directory', displayName: 'OS Secrets Directory', role: 'Sensitive System Files', tier: 'Data', accent: 'red', relevance: 'Holds `/etc/passwd` & `.env`.', securityNotes: [] },
    { objectName: 'Path_Canonicalizer_Jail', displayName: 'Canonical Jail Guard', role: 'Realpath Enforcer', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Asserts `resolved.startsWith(BASE + sep)`.', securityNotes: [] },
    { objectName: 'File_Path_Request', displayName: 'Path Request Token', role: 'Animated File Query', tier: 'Transport', accent: 'cyan', relevance: 'Moves from caller through resolver.', securityNotes: [] },
    { objectName: 'System_Password_File', displayName: 'Leaked System File', role: 'Exfiltrated OS Secret', tier: 'Transport', accent: 'red', relevance: 'Exfiltrated secret payload.', securityNotes: [] },
  ],
  actions: PATH_TRAVERSAL_ACTIONS,
  timelineEvents: PATH_TRAVERSAL_TIMELINE,
  educationalSections: PATH_TRAVERSAL_SECTIONS,
  threeLevelGuide: PATH_TRAVERSAL_THREE_LEVEL,
  codeComparison: PATH_TRAVERSAL_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'resolver', label: 'Resolver & Jail', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'os-secrets', label: 'OS Secrets Vault', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: PATH_TRAVERSAL_QUIZ,
  inSceneHotspots: [
    { id: 'hs-pt-norm', objectName: 'Normal_Reader', offset: [0, 2.6, 0], label: 'Fetch PDF', tone: 'cyan', actionId: 'normal-asset-fetch' },
    { id: 'hs-pt-atk', objectName: 'Traversal_Attacker', offset: [0, 2.6, 0], label: 'Traverse ../', tone: 'red', actionId: 'dot-dot-slash-escape' },
    { id: 'hs-pt-res', objectName: 'Path_Resolver_Engine', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-pt-fix', objectName: 'Path_Canonicalizer_Jail', offset: [0, 2.5, 0], label: 'Root Jail', tone: 'emerald', actionId: 'fix-canonical-jail' },
  ],
  codeExecutionPresets: PATH_TRAVERSAL_CODE_PRESETS,
};
