import type { VulnerabilityModuleConfig } from '../types';
import { FILE_UPLOAD_ACTIONS } from './animationMapping';
import {
  FILE_UPLOAD_CODE_COMPARISON,
  FILE_UPLOAD_CODE_PRESETS,
  FILE_UPLOAD_QUIZ,
  FILE_UPLOAD_SECTIONS,
  FILE_UPLOAD_THREE_LEVEL,
} from './content';
import { FILE_UPLOAD_TIMELINE } from './timeline';

export const fileUploadModule: VulnerabilityModuleConfig = {
  id: 'file-upload',
  owaspCode: 'UPLOAD-19 · A06',
  title: 'Unrestricted File Upload',
  tagline: 'Spoofing MIME headers to plant webshells inside executable roots',
  description:
    'Trace a disguised `shell.php.jpg` bypass past header-only checks into a public upload directory, watch webshell execution trigger, and lock it down with magic-byte checks + re-encoding + isolated object storage.',
  defaultGlbPath: '/models/file-upload.glb',
  expectedObjects: [
    { objectName: 'Avatar_Uploader', displayName: 'Legitimate Uploader', role: 'Normal Image Sender', tier: 'Client', accent: 'cyan', relevance: 'Uploads genuine `avatar.png`.', securityNotes: [] },
    { objectName: 'Malicious_Uploader', displayName: 'Malicious Uploader', role: 'Webshell Author', tier: 'Client', accent: 'red', relevance: 'Spoofs `image/jpeg` on PHP/HTML payload.', securityNotes: [] },
    { objectName: 'Upload_API_Handler', displayName: '/api/avatar Handler', role: 'Upload Receiver', tier: 'Application', accent: 'blue', relevance: 'Accepts multipart file buffers.', securityNotes: [] },
    { objectName: 'MIME_Magic_Inspector', displayName: 'Magic-Byte Inspector', role: 'Signature Verifier', tier: 'Identity & Policy', accent: 'amber', relevance: 'Inspects true binary file headers & re-encodes.', securityNotes: [] },
    { objectName: 'Public_Upload_Bucket', displayName: '/uploads/ Directory', role: 'Storage Target', tier: 'Access Gate', accent: 'amber', relevance: 'Publicly served folder vulnerable if executable.', securityNotes: [] },
    { objectName: 'Web_Exec_Engine', displayName: 'Server Exec Engine', role: 'Code Runtime', tier: 'Data', accent: 'red', relevance: 'Executes scripts if stored in web root.', securityNotes: [] },
    { objectName: 'Isolated_Bucket_Shield', displayName: 'Isolated Bucket Guard', role: 'Non-Exec CDN Policy', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Quarantines uploads to non-executable UUID bucket.', securityNotes: [] },
    { objectName: 'Uploaded_File_Archive', displayName: 'Uploaded File Packet', role: 'Multipart Buffer', tier: 'Transport', accent: 'cyan', relevance: 'Moves from client through verification.', securityNotes: [] },
    { objectName: 'Webshell_Exec_Beacon', displayName: 'Webshell Exec Beacon', role: 'RCE Beacon Token', tier: 'Transport', accent: 'red', relevance: 'Signals active remote shell compromise.', securityNotes: [] },
  ],
  actions: FILE_UPLOAD_ACTIONS,
  timelineEvents: FILE_UPLOAD_TIMELINE,
  educationalSections: FILE_UPLOAD_SECTIONS,
  threeLevelGuide: FILE_UPLOAD_THREE_LEVEL,
  codeComparison: FILE_UPLOAD_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'bucket', label: 'Inspector & Bucket', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'exec', label: 'Exec Engine & Shield', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: FILE_UPLOAD_QUIZ,
  inSceneHotspots: [
    { id: 'hs-upl-norm', objectName: 'Avatar_Uploader', offset: [0, 2.6, 0], label: 'Upload PNG', tone: 'cyan', actionId: 'normal-image-upload' },
    { id: 'hs-upl-atk', objectName: 'Malicious_Uploader', offset: [0, 2.6, 0], label: 'Upload Shell', tone: 'red', actionId: 'disguised-webshell' },
    { id: 'hs-upl-insp', objectName: 'MIME_Magic_Inspector', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-upl-fix', objectName: 'Isolated_Bucket_Shield', offset: [0, 2.5, 0], label: 'Magic + Isolate', tone: 'emerald', actionId: 'fix-magic-isolation' },
  ],
  codeExecutionPresets: FILE_UPLOAD_CODE_PRESETS,
};
