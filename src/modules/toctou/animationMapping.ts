import type { ModuleActionSpec } from '../types';

export const TOCTOU_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'single-valid-redeem',
    label: 'Single Valid Redeem',
    shortLabel: 'Normal',
    expectedClipName: 'Single_Valid_Redeem',
    description: 'User redeems one $100 coupon sequentially; balance updates cleanly from $100 to $0.',
    tone: 'cyan',
    sceneSectionId: 'toctou-intro',
  },
  {
    id: 'concurrent-double-spend',
    label: 'Send Concurrent Threads',
    shortLabel: 'Race x2',
    expectedClipName: 'Concurrent_Double_Spend',
    description: 'Thread A & Thread B hit Balance_Check_Gate at the exact same millisecond before either commits.',
    tone: 'amber',
    sceneSectionId: 'toctou-mechanics',
  },
  {
    id: 'balance-overdraw-impact',
    label: 'Double-Spend $200',
    shortLabel: 'Overdraw',
    expectedClipName: 'Balance_Overdraw_Impact',
    description: 'Both threads observe `$100 >= $100` (TOCTOU window) and debit twice from Coupon_Balance_Drawer!',
    tone: 'red',
    sceneSectionId: 'toctou-impact',
  },
  {
    id: 'fix-atomic-lock',
    label: 'Enable Atomic Row Lock',
    shortLabel: 'Fix (Atomic)',
    expectedClipName: 'Atomic_Row_Lock_Fix',
    description: 'Atomic SQL conditional update (`WHERE balance >= $1`) + transaction mutex serializes concurrent callers.',
    tone: 'emerald',
    sceneSectionId: 'toctou-prevention',
  },
  {
    id: 'verify-mutex-safe',
    label: 'Verify Race Rejected',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_Mutex_Serialization',
    description: 'Thread A succeeds cleanly once; Thread B sees updated $0 balance and fails cleanly with 409 Conflict.',
    tone: 'blue',
    sceneSectionId: 'toctou-prevention',
  },
];
