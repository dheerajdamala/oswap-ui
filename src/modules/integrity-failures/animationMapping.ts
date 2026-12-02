import type { ModuleActionSpec } from '../types';

export const INTEGRITY_FAILURES_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'signed-update',
    label: 'Signed Update Flow',
    shortLabel: 'Signed Pkg',
    expectedClipName: 'Trusted_Signed_Update',
    description:
      'Signed_Data_Bundle rolls cleanly down Artifact_Conveyor into App_Deserializer with an intact cryptographic seal.',
    tone: 'blue',
    sceneSectionId: 'int-intro',
  },
  {
    id: 'mitm-tamper',
    label: 'Tamper In-Transit Data',
    shortLabel: 'Tamper Data',
    expectedClipName: 'MITM_Update_Tampering',
    description:
      'MITM_Tamper_Booth intercepts an unverified update and swaps in Tampered_Object containing `{ "isAdmin": true }`.',
    tone: 'amber',
    sceneSectionId: 'int-vectors',
  },
  {
    id: 'insecure-deser',
    label: 'Unsafe Deserialization',
    shortLabel: 'Deserialize',
    expectedClipName: 'Insecure_Deserialization',
    description:
      'Without checking digital signatures, App_Deserializer unpacks Tampered_Object and elevates Admin_State_Vault (`isAdmin=true!`).',
    tone: 'red',
    sceneSectionId: 'int-impact',
  },
  {
    id: 'sig-verify-fix',
    label: 'Enforce HMAC / Ed25519',
    shortLabel: 'Sign Check',
    expectedClipName: 'Signature_Verification_Fix',
    description:
      'Signature_Verifier raises Integrity_Shield_Dome and activates strict Ed25519/HMAC verification prior to deserialization.',
    tone: 'emerald',
    sceneSectionId: 'int-prevention',
  },
  {
    id: 'verify-integrity',
    label: 'Test Tamper Rejection',
    shortLabel: 'Verify Sig',
    expectedClipName: 'Verified_Integrity_Check',
    description:
      'Tampered_Object fails verification and bounces off Integrity_Shield_Dome while Signed_Data_Bundle succeeds cleanly.',
    tone: 'cyan',
    sceneSectionId: 'int-prevention',
  },
];
