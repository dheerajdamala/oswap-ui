import type { ModuleActionSpec } from '../types';

export const INSECURE_DESIGN_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'valid-workflow',
    label: 'Normal Flow',
    shortLabel: 'Valid Flow',
    expectedClipName: 'Valid_User_Workflow',
    description:
      'Customer_Kiosk sends Design_Request_Token through Password_Reset_Counter verification cleanly before reaching Business_Vault.',
    tone: 'blue',
    sceneSectionId: 'design-intro',
  },
  {
    id: 'workflow-bypass',
    label: 'Alley Bypass',
    shortLabel: 'Skip Step',
    expectedClipName: 'Workflow_Bypass_Flaw',
    description:
      'Bot_Attacker_Swarm walks straight through unguarded Checkout_Bypass_Door, skipping verification steps.',
    tone: 'amber',
    sceneSectionId: 'design-vectors',
  },
  {
    id: 'unlimited-guess',
    label: 'Spin Unlimited',
    shortLabel: 'No Limit',
    expectedClipName: 'Unlimited_Guess_Abuse',
    description:
      'Missing anti-automation design lets Bot_Attacker_Swarm spin Security_Questions_Wheel endlessly and drain Promo_Credit_Stack.',
    tone: 'red',
    sceneSectionId: 'design-impact',
  },
  {
    id: 'threat-redesign',
    label: 'Threat Model Fix',
    shortLabel: 'Redesign',
    expectedClipName: 'Threat_Model_Redesign',
    description:
      'Threat_Model_Blueprint walls off Checkout_Bypass_Door and engages the purple Rate_Limiter_Turnstile.',
    tone: 'emerald',
    sceneSectionId: 'design-prevention',
  },
  {
    id: 'verify-design',
    label: 'Test Guarded Flow',
    shortLabel: 'Verify',
    expectedClipName: 'Verified_Secure_Design',
    description:
      'Rate_Limiter_Turnstile halts the bot swarm with HTTP 429 while Customer_Kiosk finishes full verified workflow.',
    tone: 'cyan',
    sceneSectionId: 'design-prevention',
  },
];
