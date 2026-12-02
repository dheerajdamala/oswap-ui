import type { VulnerabilityModuleConfig } from '../types';
import { CRYPTOGRAPHIC_FAILURES_ACTIONS } from './animationMapping';
import {
  CRYPTOGRAPHIC_FAILURES_CODE,
  CRYPTOGRAPHIC_FAILURES_PRESETS,
  CRYPTOGRAPHIC_FAILURES_QUIZ,
  CRYPTOGRAPHIC_FAILURES_SECTIONS,
  CRYPTOGRAPHIC_FAILURES_THREE_LEVEL,
} from './content';
import { CRYPTOGRAPHIC_FAILURES_TIMELINE } from './timeline';

export const cryptographicFailuresModule: VulnerabilityModuleConfig = {
  id: 'cryptographic-failures',
  owaspCode: 'A04:2025',
  title: 'Cryptographic Failures',
  tagline: 'Missing encryption, plaintext transit, and weak ciphers',
  description:
    'Watch how unencrypted HTTP and weak MD5/ECB ciphers expose credit cards and passwords to network sniffers—and how TLS 1.3, AES-256-GCM, and Argon2id seal every secret.',
  defaultGlbPath: '/models/cryptographic-failures.glb',
  expectedObjects: [
    { objectName: 'Sender_Alice', displayName: 'Alice (Sender)', role: 'Client', tier: 'Client', accent: 'blue', relevance: 'Sends card and login secrets.', securityNotes: ['Requires HTTPS + TLS 1.3 before sending sensitive fields.'] },
    { objectName: 'Attacker_Eavesdropper', displayName: 'Wire Sniffer', role: 'Passive Eavesdropper', tier: 'Client', accent: 'amber', relevance: 'Listens on open wireless/network traffic.', securityNotes: ['Blocked once AEAD + TLS 1.3 are enforced.'] },
    { objectName: 'Cipher_Engine_Weak', displayName: 'Weak Cipher (MD5/ECB)', role: 'Deprecated Crypto', tier: 'Application', accent: 'amber', relevance: 'Exposes predictable blocks and fast unsalted hashes.', securityNotes: ['Replace MD5/ECB with Argon2id and AES-GCM.'] },
    { objectName: 'TLS_Tunnel_Bridge', displayName: 'Network Wire Bridge', role: 'Transport Path', tier: 'Transport', accent: 'cyan', relevance: 'Connects Alice cleanly to Secret_Database.', securityNotes: ['Must enforce TLS 1.3 and HSTS.'] },
    { objectName: 'Key_Vault_KMS', displayName: 'KMS Key Vault', role: 'Key Management', tier: 'Identity & Policy', accent: 'cyan', relevance: 'Issues and rotates cryptographic keys.', securityNotes: ['Keep keys outside source code in KMS/HSM.'] },
    { objectName: 'Secret_Database', displayName: 'Secret Database Vault', role: 'Storage Tier', tier: 'Data', accent: 'blue', relevance: 'Stores encrypted card records and password hashes.', securityNotes: ['Always encrypt sensitive columns at rest.'] },
    { objectName: 'TLS_Encrypt_Shield', displayName: 'TLS 1.3 Shield', role: 'Transport Control', tier: 'Perimeter', accent: 'emerald', relevance: 'Armors TLS_Tunnel_Bridge against wiretap inspection.', securityNotes: ['Reject TLS < 1.2 connections.'] },
    { objectName: 'Plaintext_Message', displayName: 'Plaintext Secret', role: 'Unprotected Payload', tier: 'Transport', accent: 'red', relevance: 'Readable by any passive observer on HTTP.', securityNotes: ['Never send raw secrets over HTTP.'] },
    { objectName: 'Encrypted_Ciphertext', displayName: 'AES-GCM Ciphertext', role: 'Armored Payload', tier: 'Transport', accent: 'emerald', relevance: 'Authenticated encrypted parcel unreadable to attackers.', securityNotes: ['Includes authentication tag against tampering.'] },
  ],
  actions: CRYPTOGRAPHIC_FAILURES_ACTIONS,
  timelineEvents: CRYPTOGRAPHIC_FAILURES_TIMELINE,
  educationalSections: CRYPTOGRAPHIC_FAILURES_SECTIONS,
  threeLevelGuide: CRYPTOGRAPHIC_FAILURES_THREE_LEVEL,
  codeComparison: CRYPTOGRAPHIC_FAILURES_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Plaza', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'wiretap', label: 'Sniffer & Wire', position: [0, 5.5, 9.0], target: [0, 1.2, -1.5] },
    { id: 'engines', label: 'Cipher & KMS', position: [0, 6.2, 10.5], target: [0, 1.4, 4.5] },
  ],
  quiz: CRYPTOGRAPHIC_FAILURES_QUIZ,
  inSceneHotspots: [
    { id: 'cry-hs-1', objectName: 'Sender_Alice', offset: [0, 2.5, 0], label: 'Send HTTP', tone: 'blue', actionId: 'plaintext-transit' },
    { id: 'cry-hs-2', objectName: 'Attacker_Eavesdropper', offset: [0, 2.5, 0], label: 'Sniff Wire', tone: 'amber', actionId: 'eavesdrop-sniff' },
    { id: 'cry-hs-3', objectName: 'Cipher_Engine_Weak', offset: [0, 2.6, 0], label: 'Crack MD5', tone: 'red', actionId: 'weak-cipher' },
    { id: 'cry-hs-4', objectName: 'Key_Vault_KMS', offset: [0, 2.6, 0], label: 'Enable TLS 1.3', tone: 'emerald', actionId: 'enable-tls-aes' },
    { id: 'cry-hs-5', objectName: 'Secret_Database', offset: [0, 2.7, 0], label: 'Verify Safe', tone: 'cyan', actionId: 'verify-encrypted' },
  ],
  codeExecutionPresets: CRYPTOGRAPHIC_FAILURES_PRESETS,
};
