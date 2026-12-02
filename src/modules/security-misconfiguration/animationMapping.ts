import type { ModuleActionSpec } from '../types';

export const SECURITY_MISCONFIGURATION_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'default-setup',
    label: 'Default Setup',
    shortLabel: 'Defaults',
    expectedClipName: 'Default_Insecure_Setup',
    description:
      'Admin deploys Web_App_Server leaving factory default password, debug mode, and public bucket switches ON.',
    tone: 'blue',
    sceneSectionId: 'misconf-intro',
  },
  {
    id: 'default-creds',
    label: 'Try Default Login',
    shortLabel: 'Default Key',
    expectedClipName: 'Default_Credentials_Access',
    description:
      'Attacker walks up to Admin_Console_Door and unlocks it immediately using default admin/1234.',
    tone: 'amber',
    sceneSectionId: 'misconf-vectors',
  },
  {
    id: 'error-exposure',
    label: 'Trigger Debug Leak',
    shortLabel: 'Error Leak',
    expectedClipName: 'Error_Stack_Exposure',
    description:
      'Debug_Error_Screen pops up broadcasting internal database credentials and stack traces to the attacker.',
    tone: 'red',
    sceneSectionId: 'misconf-impact',
  },
  {
    id: 'harden-config',
    label: 'Harden Settings',
    shortLabel: 'Harden',
    expectedClipName: 'Hardened_Configuration',
    description:
      'Admin flips all 3 configuration switches to secure and deploys the purple Security_Hardening_Shield.',
    tone: 'emerald',
    sceneSectionId: 'misconf-prevention',
  },
  {
    id: 'verify-hardened',
    label: 'Test Secure Server',
    shortLabel: 'Verify',
    expectedClipName: 'Verified_Hardened_Access',
    description:
      'Attacker is blocked by Security_Hardening_Shield while Admin accesses the hardened server safely.',
    tone: 'cyan',
    sceneSectionId: 'misconf-prevention',
  },
];
