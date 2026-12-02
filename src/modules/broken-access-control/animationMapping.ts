import type { ModuleActionSpec } from '../types';

/**
 * UI-to-Blender Animation Mapping for A01:2025 — Broken Access Control.
 * Each action maps to an independent NLA clip exported from Blender.
 */
export const BROKEN_ACCESS_CONTROL_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-access',
    label: 'Normal Access',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Authorized_Access',
    description:
      'Alice authenticates cleanly and accesses her own resource (/api/users/101/profile) with valid ownership.',
    tone: 'cyan',
    sceneSectionId: 'authn-vs-authz',
  },
  {
    id: 'launch-attack',
    label: 'Launch Attack',
    shortLabel: 'Attack',
    expectedClipName: 'Unauthorized_Access_Attempt',
    description:
      'Attacker tampers the object identifier from /101 to /102. AuthN succeeds, and missing AuthZ approves it.',
    tone: 'amber',
    sceneSectionId: 'idor-demo',
  },
  {
    id: 'show-impact',
    label: 'Show Impact',
    shortLabel: 'Impact',
    expectedClipName: 'Data_Exposure',
    description:
      'Database returns Bob’s protected profile (#102) directly to the attacker, triggering a breach alert.',
    tone: 'red',
    sceneSectionId: 'impact',
  },
  {
    id: 'fix-vulnerability',
    label: 'Fix Vulnerability',
    shortLabel: 'Fix',
    expectedClipName: 'Access_Control_Fix',
    description:
      'Server-side ownership validation enforces session.userId === resource.ownerId and returns HTTP 403 Forbidden.',
    tone: 'emerald',
    sceneSectionId: 'prevention',
  },
  {
    id: 'test-secure-access',
    label: 'Test Secure Access',
    shortLabel: 'Verify',
    expectedClipName: 'Secure_Access',
    description:
      'Post-fix regression test confirms Alice still accesses her own /api/users/101/profile seamlessly.',
    tone: 'blue',
    sceneSectionId: 'prevention',
  },
];
