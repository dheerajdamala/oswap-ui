import type { ModuleActionSpec } from '../types';

export const IDOR_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-invoice-lookup',
    label: 'Fetch Own Invoice (1001)',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Invoice_Lookup',
    description: 'Alice queries `/api/invoices/1001` and receives her own invoice record.',
    tone: 'cyan',
    sceneSectionId: 'idor-intro',
  },
  {
    id: 'numeric-id-tamper',
    label: 'Change ID 1001 -> 1002',
    shortLabel: 'Tamper ID',
    expectedClipName: 'Numeric_ID_Tampering',
    description: 'Authenticated attacker changes URL parameter from 1001 to 1002 without permission.',
    tone: 'amber',
    sceneSectionId: 'idor-mechanics',
  },
  {
    id: 'bob-invoice-leak',
    label: 'Leak Bob’s Invoice',
    shortLabel: 'Leak Record',
    expectedClipName: 'Bob_Invoice_Leak',
    description: 'Backend executes `WHERE id = 1002` with no owner check and returns Bob’s private PDF.',
    tone: 'red',
    sceneSectionId: 'idor-impact',
  },
  {
    id: 'fix-ownership-acl',
    label: 'Enforce Owner ACL + UUID',
    shortLabel: 'Fix (ACL+UUID)',
    expectedClipName: 'Ownership_ACL_And_UUID_Fix',
    description: 'Query scopes every read with `AND owner_id = req.user.id` and uses non-enumerable UUIDs.',
    tone: 'emerald',
    sceneSectionId: 'idor-prevention',
  },
  {
    id: 'verify-idor-blocked',
    label: 'Verify Cross-User Denied',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_IDOR_Blocked',
    description: 'Tampered ID fails ownership check cleanly with 403/404; Bob’s data remains untouched.',
    tone: 'blue',
    sceneSectionId: 'idor-prevention',
  },
];
