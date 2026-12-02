import type { ModuleActionSpec } from '../types';

export const CRYPTOGRAPHIC_FAILURES_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'plaintext-transit',
    label: 'Send Unencrypted',
    shortLabel: 'Plaintext',
    expectedClipName: 'Plaintext_Transmission',
    description:
      'Sender_Alice sends Plaintext_Message across open HTTP bridge where every field is readable.',
    tone: 'blue',
    sceneSectionId: 'crypto-intro',
  },
  {
    id: 'eavesdrop-sniff',
    label: 'Sniff Open Wire',
    shortLabel: 'Sniff',
    expectedClipName: 'Eavesdropper_Sniff',
    description:
      'Attacker_Eavesdropper intercepts Plaintext_Message mid-street and reads card details in clear text.',
    tone: 'amber',
    sceneSectionId: 'crypto-vectors',
  },
  {
    id: 'weak-cipher',
    label: 'Crack Weak MD5',
    shortLabel: 'Crack MD5',
    expectedClipName: 'Weak_Cipher_Crack',
    description:
      'Cipher_Engine_Weak uses deprecated MD5/ECB patterns allowing rapid hash recovery from Secret_Database.',
    tone: 'red',
    sceneSectionId: 'crypto-impact',
  },
  {
    id: 'enable-tls-aes',
    label: 'Enable TLS 1.3 & AES',
    shortLabel: 'Encrypt',
    expectedClipName: 'TLS_AES_Encryption_Fix',
    description:
      'Key_Vault_KMS rotates fresh keys, armors TLS_Encrypt_Shield over the bridge, and seals data into Encrypted_Ciphertext.',
    tone: 'emerald',
    sceneSectionId: 'crypto-prevention',
  },
  {
    id: 'verify-encrypted',
    label: 'Test Sniffer Block',
    shortLabel: 'Verify TLS',
    expectedClipName: 'Verified_Encrypted_Transit',
    description:
      'Sniffer probe fails against Encrypted_Ciphertext while Secret_Database persists salted Argon2id credentials.',
    tone: 'cyan',
    sceneSectionId: 'crypto-prevention',
  },
];
