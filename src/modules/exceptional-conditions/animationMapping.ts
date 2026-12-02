import type { ModuleActionSpec } from '../types';

export const EXCEPTIONAL_CONDITIONS_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-tx',
    label: 'Normal Transaction',
    shortLabel: 'Valid Tx',
    expectedClipName: 'Normal_Transaction_Flow',
    description:
      'Caller_Client submits a valid request through Payment_Auth_Router, passes Fail_Open_Gate, and commits cleanly to Transaction_Ledger_Vault.',
    tone: 'blue',
    sceneSectionId: 'exc-intro',
  },
  {
    id: 'unhandled-crash',
    label: 'Trigger Crash Input',
    shortLabel: 'Trigger Crash',
    expectedClipName: 'Unhandled_Exception_Crash',
    description:
      'Chaos_Attacker sends Crash_Trigger_Payload (`null / timeout`) causing Exception_Storm_Cloud to erupt above Payment_Auth_Router.',
    tone: 'amber',
    sceneSectionId: 'exc-vectors',
  },
  {
    id: 'fail-open-impact',
    label: 'Fail-Open Bypass',
    shortLabel: 'Fail Open',
    expectedClipName: 'Fail_Open_Bypass_Impact',
    description:
      'A bad `catch (err) { return true; }` FAILS OPEN: Fail_Open_Gate swings wide open and corrupts Transaction_Ledger_Vault.',
    tone: 'red',
    sceneSectionId: 'exc-impact',
  },
  {
    id: 'fail-closed-fix',
    label: 'Arm Circuit Breaker',
    shortLabel: 'Fail Closed',
    expectedClipName: 'Fail_Closed_Circuit_Breaker',
    description:
      'Circuit_Breaker_Engine flips its lever, enforces atomic DB rollback, and deploys Fail_Closed_Barrier (deny by default).',
    tone: 'emerald',
    sceneSectionId: 'exc-prevention',
  },
  {
    id: 'verify-resilient',
    label: 'Test Safe Error Halt',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_Resilient_Handling',
    description:
      'Crash input still triggers controlled error handling while Fail_Closed_Barrier stays locked (503 Fail Closed, zero ledger damage).',
    tone: 'cyan',
    sceneSectionId: 'exc-prevention',
  },
];
