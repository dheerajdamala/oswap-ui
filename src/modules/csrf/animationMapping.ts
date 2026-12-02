import type { ModuleActionSpec } from '../types';

export const CSRF_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-transfer',
    label: 'Normal Bank Transfer',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Bank_Transfer',
    description: 'Alice deliberately submits a transfer form from bank.app with valid session + token.',
    tone: 'cyan',
    sceneSectionId: 'csrf-intro',
  },
  {
    id: 'evil-auto-submit',
    label: 'Load Evil Auto-Form',
    shortLabel: 'Evil Page',
    expectedClipName: 'Evil_Page_Auto_Submit',
    description: 'Evil_Promo_Site hides an auto-submitting POST form targeting bank.app/transfer.',
    tone: 'amber',
    sceneSectionId: 'csrf-mechanics',
  },
  {
    id: 'forged-cookie-transfer',
    label: 'Replay Ambient Cookie',
    shortLabel: 'Forged Req',
    expectedClipName: 'Ambient_Cookie_Transfer',
    description: 'Browser automatically attaches Session_Cookie_Tag, executing unauthorized transfer.',
    tone: 'red',
    sceneSectionId: 'csrf-impact',
  },
  {
    id: 'fix-csrf-token',
    label: 'Add Token + SameSite',
    shortLabel: 'Fix (Token)',
    expectedClipName: 'CSRF_Token_And_SameSite_Fix',
    description: 'Synchronizer CSRF token and SameSite=Lax prevent cross-site state changes.',
    tone: 'emerald',
    sceneSectionId: 'csrf-prevention',
  },
  {
    id: 'verify-csrf-blocked',
    label: 'Verify Attack Blocked',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_CSRF_Rejection',
    description: 'Forged request lacks unpredictable X-CSRF-Token and is rejected with 403 Forbidden.',
    tone: 'blue',
    sceneSectionId: 'csrf-prevention',
  },
];
