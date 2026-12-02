import type { VulnerabilityModuleConfig } from '../types';
import { INSECURE_DESIGN_ACTIONS } from './animationMapping';
import {
  INSECURE_DESIGN_CODE,
  INSECURE_DESIGN_PRESETS,
  INSECURE_DESIGN_QUIZ,
  INSECURE_DESIGN_SECTIONS,
  INSECURE_DESIGN_THREE_LEVEL,
} from './content';
import { INSECURE_DESIGN_TIMELINE } from './timeline';

export const insecureDesignModule: VulnerabilityModuleConfig = {
  id: 'insecure-design',
  owaspCode: 'A06:2025',
  title: 'Insecure Design',
  tagline: 'Missing threat modeling, workflow skips, and unlimited abuse',
  description:
    'Discover how architectural flaws—like an unguarded checkout/reset shortcut alley and missing rate limits—let bots skip verification and drain vaults even without traditional injection bugs.',
  defaultGlbPath: '/models/insecure-design.glb',
  expectedObjects: [
    { objectName: 'Customer_Kiosk', displayName: 'Customer Kiosk', role: 'Legitimate User', tier: 'Client', accent: 'blue', relevance: 'Follows intended multi-step verification.', securityNotes: ['Bound by strict server-side step tracking.'] },
    { objectName: 'Bot_Attacker_Swarm', displayName: 'Bot Attacker Swarm', role: 'Automated Abuser', tier: 'Client', accent: 'amber', relevance: 'Exploits workflow skips and missing rate limits.', securityNotes: ['Blocked by Rate_Limiter_Turnstile + CAPTCHA/throttling.'] },
    { objectName: 'Checkout_Bypass_Door', displayName: 'Unguarded Bypass Alley', role: 'Missing Step Check', tier: 'Access Gate', accent: 'red', relevance: 'Allows callers to jump straight to final action without prior steps.', securityNotes: ['Seal behind server-side state machine verification.'] },
    { objectName: 'Password_Reset_Counter', displayName: 'Verification Counter', role: 'Business Workflow', tier: 'Application', accent: 'blue', relevance: 'Intended identity check stage.', securityNotes: ['All final endpoints must verify this stage completed.'] },
    { objectName: 'Security_Questions_Wheel', displayName: 'Predictable Question Wheel', role: 'Weak Recovery Design', tier: 'Application', accent: 'amber', relevance: 'Demonstrates guessable KBA answers without velocity caps.', securityNotes: ['Replace KBA with cryptographic email/TOTP challenges.'] },
    { objectName: 'Rate_Limiter_Turnstile', displayName: 'Rate Limiter Turnstile', role: 'Velocity Control', tier: 'Perimeter', accent: 'emerald', relevance: 'Enforces per-IP and per-account throttling.', securityNotes: ['Returns HTTP 429 on automated bursts.'] },
    { objectName: 'Threat_Model_Blueprint', displayName: 'Threat Model Blueprint', role: 'Security Architecture', tier: 'Identity & Policy', accent: 'cyan', relevance: 'Applies STRIDE & abuse-case protections across the entire system.', securityNotes: ['Review during initial feature architecture.'] },
    { objectName: 'Business_Vault', displayName: 'Business Vault', role: 'Protected Assets', tier: 'Data', accent: 'emerald', relevance: 'Holds Promo_Credit_Stack and user accounts.', securityNotes: ['Protected only when upstream workflow design enforces controls.'] },
    { objectName: 'Design_Request_Token', displayName: 'Workflow Token', role: 'Request State', tier: 'Transport', accent: 'cyan', relevance: 'Represents a request moving through valid vs bypass lanes.', securityNotes: ['Track workflow stage strictly server-side.'] },
  ],
  actions: INSECURE_DESIGN_ACTIONS,
  timelineEvents: INSECURE_DESIGN_TIMELINE,
  educationalSections: INSECURE_DESIGN_SECTIONS,
  threeLevelGuide: INSECURE_DESIGN_THREE_LEVEL,
  codeComparison: INSECURE_DESIGN_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'bypass-alley', label: 'Bypass Alley', position: [5.5, 5.2, 8.8], target: [4.0, 1.1, 0.0] },
    { id: 'blueprint', label: 'Blueprint & Vault', position: [0, 6.4, 11.0], target: [0, 1.4, 4.5] },
  ],
  quiz: INSECURE_DESIGN_QUIZ,
  inSceneHotspots: [
    { id: 'des-hs-1', objectName: 'Customer_Kiosk', offset: [0, 2.5, 0], label: 'Valid Flow', tone: 'blue', actionId: 'valid-workflow' },
    { id: 'des-hs-2', objectName: 'Checkout_Bypass_Door', offset: [0, 2.7, 0], label: 'Bypass Alley', tone: 'amber', actionId: 'workflow-bypass' },
    { id: 'des-hs-3', objectName: 'Password_Reset_Counter', offset: [0, 2.8, 0], label: 'Spin Wheel', tone: 'red', actionId: 'unlimited-guess' },
    { id: 'des-hs-4', objectName: 'Threat_Model_Blueprint', offset: [0, 2.9, 0], label: 'Threat Model', tone: 'emerald', actionId: 'threat-redesign' },
    { id: 'des-hs-5', objectName: 'Rate_Limiter_Turnstile', offset: [0, 2.6, 0], label: 'Test Guard', tone: 'cyan', actionId: 'verify-design' },
  ],
  codeExecutionPresets: INSECURE_DESIGN_PRESETS,
};
