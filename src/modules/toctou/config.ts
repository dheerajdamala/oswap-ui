import type { VulnerabilityModuleConfig } from '../types';
import { TOCTOU_ACTIONS } from './animationMapping';
import { TOCTOU_CODE_COMPARISON, TOCTOU_CODE_PRESETS, TOCTOU_QUIZ, TOCTOU_SECTIONS, TOCTOU_THREE_LEVEL } from './content';
import { TOCTOU_TIMELINE } from './timeline';

export const toctouModule: VulnerabilityModuleConfig = {
  id: 'toctou',
  owaspCode: 'RACE-20 · A06',
  title: 'Race Conditions & TOCTOU',
  tagline: 'Exploiting check-before-use concurrency gaps to double-spend state',
  description:
    'Watch two concurrent requests enter the balance check at the exact same millisecond to double-spend a $100 coupon—and see atomic row-locked SQL (`WHERE balance >= 100`) serialize them cleanly.',
  defaultGlbPath: '/models/toctou.glb',
  expectedObjects: [
    { objectName: 'Normal_Buyer', displayName: 'Legitimate Buyer', role: 'Single Redeemer', tier: 'Client', accent: 'cyan', relevance: 'Submits one sequential checkout request.', securityNotes: [] },
    { objectName: 'Concurrent_Attacker', displayName: 'Parallel Race Attacker', role: 'Burst Sender (x10)', tier: 'Client', accent: 'red', relevance: 'Sends synchronized parallel requests.', securityNotes: [] },
    { objectName: 'Checkout_Race_API', displayName: '/redeem API Handler', role: 'Web Worker Pool', tier: 'Application', accent: 'blue', relevance: 'Handles concurrent HTTP POST workers.', securityNotes: [] },
    { objectName: 'Balance_Check_Gate', displayName: 'Time-of-Check Gate', role: 'Non-Atomic Read Check', tier: 'Access Gate', accent: 'amber', relevance: 'Reads `$100 >= $100` for both threads.', securityNotes: [] },
    { objectName: 'Vault_Debit_Engine', displayName: 'Time-of-Use Debit', role: 'Balance Mutator', tier: 'Application', accent: 'amber', relevance: 'Writes subtractions back to storage.', securityNotes: [] },
    { objectName: 'Mutex_Tx_Lock', displayName: 'Atomic Row Lock / Mutex', role: 'Concurrency Serialization', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Fuses check+debit atomically.', securityNotes: [] },
    { objectName: 'Coupon_Balance_Drawer', displayName: 'Wallet Balance ($100)', role: 'Shared Ledger State', tier: 'Data', accent: 'cyan', relevance: 'Holds $100 coupon credit.', securityNotes: [] },
    { objectName: 'Race_Thread_A', displayName: 'Worker Thread A', role: 'Concurrent Request #1', tier: 'Transport', accent: 'cyan', relevance: 'First racing request.', securityNotes: [] },
    { objectName: 'Race_Thread_B', displayName: 'Worker Thread B', role: 'Concurrent Request #2', tier: 'Transport', accent: 'red', relevance: 'Second parallel request hitting TOCTOU window.', securityNotes: [] },
  ],
  actions: TOCTOU_ACTIONS,
  timelineEvents: TOCTOU_TIMELINE,
  educationalSections: TOCTOU_SECTIONS,
  threeLevelGuide: TOCTOU_THREE_LEVEL,
  codeComparison: TOCTOU_CODE_COMPARISON,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.6, 18.8], target: [0, 1.0, 0] },
    { id: 'race-gap', label: 'Check vs Use Gap', position: [0, 6.2, 8.2], target: [0, 1.4, -2.5] },
    { id: 'balance', label: 'Wallet Balance', position: [3.6, 5.4, 2.4], target: [0, 1.4, -5.8] },
  ],
  quiz: TOCTOU_QUIZ,
  inSceneHotspots: [
    { id: 'hs-toc-norm', objectName: 'Normal_Buyer', offset: [0, 2.6, 0], label: 'Single Tx', tone: 'cyan', actionId: 'single-valid-redeem' },
    { id: 'hs-toc-atk', objectName: 'Concurrent_Attacker', offset: [0, 2.6, 0], label: 'Launch Race', tone: 'red', actionId: 'concurrent-double-spend' },
    { id: 'hs-toc-chk', objectName: 'Balance_Check_Gate', offset: [0, 2.8, 0], label: 'Step Code', tone: 'amber', stepCode: true },
    { id: 'hs-toc-fix', objectName: 'Mutex_Tx_Lock', offset: [0, 2.5, 0], label: 'Atomic Lock', tone: 'emerald', actionId: 'fix-atomic-lock' },
  ],
  codeExecutionPresets: TOCTOU_CODE_PRESETS,
};
