import type { VulnerabilityModuleConfig } from '../types';
import { INTEGRITY_FAILURES_ACTIONS } from './animationMapping';
import {
  INTEGRITY_FAILURES_CODE,
  INTEGRITY_FAILURES_PRESETS,
  INTEGRITY_FAILURES_QUIZ,
  INTEGRITY_FAILURES_SECTIONS,
  INTEGRITY_FAILURES_THREE_LEVEL,
} from './content';
import { INTEGRITY_FAILURES_TIMELINE } from './timeline';

export const integrityFailuresModule: VulnerabilityModuleConfig = {
  id: 'integrity-failures',
  owaspCode: 'A08:2025',
  title: 'Software or Data Integrity Failures',
  tagline: 'Unsigned updates, tampered payloads, and insecure deserialization',
  description:
    'Learn why accepting software updates, CI artifacts, or serialized data without verifying cryptographic signatures or HMAC allows tampering and privilege escalation.',
  defaultGlbPath: '/models/integrity-failures.glb',
  expectedObjects: [
    { objectName: 'Update_CDN_Origin', displayName: 'Signed Update Origin', role: 'Publisher / CDN', tier: 'Client', accent: 'blue', relevance: 'Releases signed data and firmware updates.', securityNotes: ['Sign artifacts using private offline signing keys.'] },
    { objectName: 'MITM_Tamper_Booth', displayName: 'Tamper Interceptor', role: 'Attacker Proxy', tier: 'Client', accent: 'amber', relevance: 'Swaps unsigned payloads on the wire.', securityNotes: ['Stopped by TLS + mandatory signature checks.'] },
    { objectName: 'Artifact_Conveyor', displayName: 'Data Delivery Pipeline', role: 'Transport Conduit', tier: 'Transport', accent: 'amber', relevance: 'Carries update bundles and serialized objects.', securityNotes: ['Verify integrity even inside internal pipelines.'] },
    { objectName: 'Signature_Verifier', displayName: 'Signature Verifier Arch', role: 'Integrity Gatekeeper', tier: 'Identity & Policy', accent: 'cyan', relevance: 'Validates Ed25519/HMAC seals before unpacking.', securityNotes: ['Reject any unsigned or mismatched bundle.'] },
    { objectName: 'App_Deserializer', displayName: 'App Deserializer Engine', role: 'Data Unpacker', tier: 'Application', accent: 'blue', relevance: 'Parses incoming state or update archives.', securityNotes: ['Use safe JSON schemas, never unsafe binary deserializers.'] },
    { objectName: 'Admin_State_Vault', displayName: 'Privilege State Vault', role: 'Authorization State', tier: 'Data', accent: 'blue', relevance: 'Flips privilege flag if tampered objects slip through.', securityNotes: ['Keep authorization state strictly server-side or HMAC-signed.'] },
    { objectName: 'Signed_Data_Bundle', displayName: 'Signed Data Bundle', role: 'Trusted Artifact', tier: 'Transport', accent: 'emerald', relevance: 'Carries an intact cryptographic seal.', securityNotes: ['Validates cleanly under Ed25519/HMAC.'] },
    { objectName: 'Tampered_Object', displayName: 'Tampered Object Payload', role: 'Forged Input', tier: 'Transport', accent: 'red', relevance: 'Injected `{isAdmin: true}` payload lacking valid signature.', securityNotes: ['Blocked immediately when verification is active.'] },
    { objectName: 'Integrity_Shield_Dome', displayName: 'Integrity Shield Dome', role: 'Verification Control', tier: 'Perimeter', accent: 'emerald', relevance: 'Enforces signature validation across all incoming objects.', securityNotes: ['Also apply SRI hashes on third-party browser scripts.'] },
  ],
  actions: INTEGRITY_FAILURES_ACTIONS,
  timelineEvents: INTEGRITY_FAILURES_TIMELINE,
  educationalSections: INTEGRITY_FAILURES_SECTIONS,
  threeLevelGuide: INTEGRITY_FAILURES_THREE_LEVEL,
  codeComparison: INTEGRITY_FAILURES_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'verifier', label: 'Signature Arch', position: [0, 5.5, 9.0], target: [-0.4, 1.2, 0.0] },
    { id: 'deser', label: 'Deserializer & Vault', position: [5.5, 5.5, 9.5], target: [4.8, 1.4, 2.0] },
  ],
  quiz: INTEGRITY_FAILURES_QUIZ,
  inSceneHotspots: [
    { id: 'int-hs-1', objectName: 'Update_CDN_Origin', offset: [0, 2.5, 0], label: 'Signed Flow', tone: 'blue', actionId: 'signed-update' },
    { id: 'int-hs-2', objectName: 'MITM_Tamper_Booth', offset: [0, 2.5, 0], label: 'Tamper Data', tone: 'amber', actionId: 'mitm-tamper' },
    { id: 'int-hs-3', objectName: 'App_Deserializer', offset: [0, 2.7, 0], label: 'Deserialize', tone: 'red', actionId: 'insecure-deser' },
    { id: 'int-hs-4', objectName: 'Signature_Verifier', offset: [0, 2.7, 0], label: 'Enforce Sig', tone: 'emerald', actionId: 'sig-verify-fix' },
    { id: 'int-hs-5', objectName: 'Admin_State_Vault', offset: [0, 2.7, 0], label: 'Verify Check', tone: 'cyan', actionId: 'verify-integrity' },
  ],
  codeExecutionPresets: INTEGRITY_FAILURES_PRESETS,
};
