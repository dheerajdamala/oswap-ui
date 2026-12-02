import type { ModuleActionSpec } from '../types';

export const FILE_UPLOAD_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-image-upload',
    label: 'Upload Valid PNG',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Image_Upload',
    description: 'User uploads `avatar.png` verified via magic bytes (`89 50 4E 47`) into isolated storage.',
    tone: 'cyan',
    sceneSectionId: 'upload-intro',
  },
  {
    id: 'disguised-webshell',
    label: 'Upload shell.php.jpg',
    shortLabel: 'Spoof MIME',
    expectedClipName: 'Disguised_Webshell_Upload',
    description: 'Attacker spoofs Content-Type `image/jpeg` on executable script `shell.php`.',
    tone: 'amber',
    sceneSectionId: 'upload-mechanics',
  },
  {
    id: 'remote-shell-exec',
    label: 'Execute Webshell',
    shortLabel: 'Exec Shell',
    expectedClipName: 'Remote_Shell_Execution',
    description: 'Public bucket exposes uploaded script to Web_Exec_Engine, granting remote shell.',
    tone: 'red',
    sceneSectionId: 'upload-impact',
  },
  {
    id: 'fix-magic-isolation',
    label: 'Magic Bytes + Isolated Bucket',
    shortLabel: 'Fix (Isolate)',
    expectedClipName: 'Magic_Byte_Isolation_Fix',
    description: 'Inspect real magic bytes, re-encode images, assign random UUID keys, and serve from non-exec bucket.',
    tone: 'emerald',
    sceneSectionId: 'upload-prevention',
  },
  {
    id: 'verify-upload-quarantined',
    label: 'Verify Webshell Rejected',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_Upload_Quarantined',
    description: 'Fake `image/jpeg` script fails magic-byte verification and never reaches Web_Exec_Engine.',
    tone: 'blue',
    sceneSectionId: 'upload-prevention',
  },
];
