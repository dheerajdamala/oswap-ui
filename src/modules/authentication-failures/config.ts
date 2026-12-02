import type { VulnerabilityModuleConfig } from '../types';
import { AUTHENTICATION_FAILURES_ACTIONS } from './animationMapping';
import {
  AUTHENTICATION_FAILURES_CODE,
  AUTHENTICATION_FAILURES_PRESETS,
  AUTHENTICATION_FAILURES_QUIZ,
  AUTHENTICATION_FAILURES_SECTIONS,
  AUTHENTICATION_FAILURES_THREE_LEVEL,
} from './content';
import { AUTHENTICATION_FAILURES_TIMELINE } from './timeline';

export const authenticationFailuresModule: VulnerabilityModuleConfig = {
  id: 'authentication-failures',
  owaspCode: 'A07:2025',
  title: 'Authentication Failures',
  tagline: 'Credential stuffing, missing MFA, and session hijacking',
  description:
    'See how weak passwords, missing lockout protections, and URL-exposed session tokens let attackers hijack accounts—and how MFA, rate limits, and HttpOnly session rotation keep users safe.',
  defaultGlbPath: '/models/authentication-failures.glb',
  expectedObjects: [
    { objectName: 'User_Alice_Booth', displayName: 'Alice (Valid User)', role: 'Account Owner', tier: 'Client', accent: 'blue', relevance: 'Authenticates with password and TOTP 2FA.', securityNotes: ['Protected by MFA and rotated HttpOnly cookies.'] },
    { objectName: 'Credential_Stuffer', displayName: 'Credential Stuffer', role: 'Automated Attacker', tier: 'Client', accent: 'amber', relevance: 'Replays leaked credentials and hijacks exposed badges.', securityNotes: ['Throttled by Lockout_Shield after failed attempts.'] },
    { objectName: 'Login_Gatekeeper', displayName: 'Login Gatekeeper', role: 'Auth Gateway', tier: 'Access Gate', accent: 'blue', relevance: 'Verifies identity before opening Protected_Dashboard.', securityNotes: ['Always require MFA and verify session integrity.'] },
    { objectName: 'Brute_Force_Hammer', displayName: 'Brute-Force Hammer', role: 'Stuffing Tool', tier: 'Client', accent: 'red', relevance: 'Visualizes automated password-guessing floods.', securityNotes: ['Stopped by account lockout and exponential backoff.'] },
    { objectName: 'Session_Mint_Machine', displayName: 'Session Mint Engine', role: 'Token Issuer', tier: 'Application', accent: 'cyan', relevance: 'Generates 256-bit CSPRNG session tokens.', securityNotes: ['Regenerate token on login and privilege changes.'] },
    { objectName: 'MFA_Authenticator_Tower', displayName: 'MFA 2FA Guard Tower', role: 'Multi-Factor Policy', tier: 'Identity & Policy', accent: 'emerald', relevance: 'Validates TOTP / WebAuthn second factor.', securityNotes: ['Blocks stolen-password logins immediately.'] },
    { objectName: 'Protected_Dashboard', displayName: 'User Dashboard', role: 'Private Account UI', tier: 'Data', accent: 'blue', relevance: 'Alice’s authenticated banking and profile area.', securityNotes: ['Accessible only with valid MFA-verified session.'] },
    { objectName: 'Session_Badge', displayName: 'Session Token Badge', role: 'Session Identifier', tier: 'Transport', accent: 'amber', relevance: 'Moves from minting to verification.', securityNotes: ['Never expose in URLs; set HttpOnly + Secure.'] },
    { objectName: 'Lockout_Shield', displayName: 'Lockout & Rate Barrier', role: 'Brute-Force Control', tier: 'Perimeter', accent: 'red', relevance: 'Halts credential stuffing bursts with HTTP 429.', securityNotes: ['Protect both login and password-reset endpoints.'] },
  ],
  actions: AUTHENTICATION_FAILURES_ACTIONS,
  timelineEvents: AUTHENTICATION_FAILURES_TIMELINE,
  educationalSections: AUTHENTICATION_FAILURES_SECTIONS,
  threeLevelGuide: AUTHENTICATION_FAILURES_THREE_LEVEL,
  codeComparison: AUTHENTICATION_FAILURES_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'gate', label: 'Login Gate & MFA', position: [0, 5.5, 9.5], target: [0, 1.2, 0.2] },
    { id: 'mint', label: 'Session Mint', position: [-5.5, 5.0, 9.0], target: [-3.8, 1.2, 0.6] },
  ],
  quiz: AUTHENTICATION_FAILURES_QUIZ,
  inSceneHotspots: [
    { id: 'auth-hs-1', objectName: 'User_Alice_Booth', offset: [0, 2.5, 0], label: 'MFA Login', tone: 'blue', actionId: 'valid-mfa' },
    { id: 'auth-hs-2', objectName: 'Credential_Stuffer', offset: [0, 2.5, 0], label: 'Brute Force', tone: 'amber', actionId: 'cred-stuffing' },
    { id: 'auth-hs-3', objectName: 'Session_Badge', offset: [0, 2.3, 0], label: 'Steal Badge', tone: 'red', actionId: 'session-hijack' },
    { id: 'auth-hs-4', objectName: 'MFA_Authenticator_Tower', offset: [0, 2.6, 0], label: 'Enable MFA', tone: 'emerald', actionId: 'mfa-lockout-fix' },
    { id: 'auth-hs-5', objectName: 'Protected_Dashboard', offset: [0, 2.6, 0], label: 'Test Defense', tone: 'cyan', actionId: 'verify-auth' },
  ],
  codeExecutionPresets: AUTHENTICATION_FAILURES_PRESETS,
};
