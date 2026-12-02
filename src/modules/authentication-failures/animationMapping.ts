import type { ModuleActionSpec } from '../types';

export const AUTHENTICATION_FAILURES_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'valid-mfa',
    label: 'Valid MFA Login',
    shortLabel: 'MFA Login',
    expectedClipName: 'Valid_MFA_Login',
    description:
      'Alice authenticates cleanly through MFA_Authenticator_Tower, mints a fresh Session_Badge, and enters Protected_Dashboard.',
    tone: 'blue',
    sceneSectionId: 'auth-intro',
  },
  {
    id: 'cred-stuffing',
    label: 'Brute Force / Stuffing',
    shortLabel: 'Brute Force',
    expectedClipName: 'Credential_Stuffing_Attack',
    description:
      'Credential_Stuffer fires Brute_Force_Hammer rapidly against Login_Gatekeeper without lockout controls until it yields.',
    tone: 'amber',
    sceneSectionId: 'auth-vectors',
  },
  {
    id: 'session-hijack',
    label: 'Steal URL Session',
    shortLabel: 'Session Hijack',
    expectedClipName: 'Session_Hijack_Reuse',
    description:
      'Exposed Session_Badge (`?sid=101`) is snatched mid-air by Credential_Stuffer to impersonate Alice without a password.',
    tone: 'red',
    sceneSectionId: 'auth-impact',
  },
  {
    id: 'mfa-lockout-fix',
    label: 'Enable MFA & Lockout',
    shortLabel: 'Enable MFA',
    expectedClipName: 'MFA_And_Lockout_Fix',
    description:
      'MFA_Authenticator_Tower enforces TOTP 2FA, Session_Mint_Machine rotates HttpOnly tokens, and Lockout_Shield locks out guessing.',
    tone: 'emerald',
    sceneSectionId: 'auth-prevention',
  },
  {
    id: 'verify-auth',
    label: 'Test Account Defense',
    shortLabel: 'Verify Auth',
    expectedClipName: 'Verified_Auth_Protection',
    description:
      'Credential stuffing hits Lockout_Shield (429 Locked) while Alice accesses Protected_Dashboard cleanly.',
    tone: 'cyan',
    sceneSectionId: 'auth-prevention',
  },
];
