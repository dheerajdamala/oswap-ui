import type { ModuleActionSpec } from '../types';

export const XXE_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-xml-parse',
    label: 'Normal XML Order',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_XML_Parse',
    description: 'Partner submits standard `<order><sku>A102</sku></order>` XML without DTD declarations.',
    tone: 'cyan',
    sceneSectionId: 'xxe-intro',
  },
  {
    id: 'inject-dtd-xxe',
    label: 'Inject <!ENTITY xxe>',
    shortLabel: 'Inject XXE',
    expectedClipName: 'DTD_Entity_Injection',
    description: 'Attacker includes `<!DOCTYPE ... <!ENTITY xxe SYSTEM "file:///etc/passwd">>` in upload.',
    tone: 'amber',
    sceneSectionId: 'xxe-mechanics',
  },
  {
    id: 'xxe-file-leak',
    label: 'Read /etc/passwd',
    shortLabel: 'Leak File',
    expectedClipName: 'Local_File_Disclosure',
    description: 'XML parser expands `&xxe;` entity by reading local OS file and returning it.',
    tone: 'red',
    sceneSectionId: 'xxe-impact',
  },
  {
    id: 'fix-disable-dtd',
    label: 'Disable DTD & Entities',
    shortLabel: 'Fix (No DTD)',
    expectedClipName: 'Disable_External_Entities_Fix',
    description: 'Hardened XML parser sets `disallow-doctype-decl=true` and disables external entities.',
    tone: 'emerald',
    sceneSectionId: 'xxe-prevention',
  },
  {
    id: 'verify-xxe-safe',
    label: 'Verify XXE Rejected',
    shortLabel: 'Verify Safe',
    expectedClipName: 'Verified_XXE_Rejected',
    description: 'DOCTYPE declarations are rejected immediately with 400 Bad Request.',
    tone: 'blue',
    sceneSectionId: 'xxe-prevention',
  },
];
