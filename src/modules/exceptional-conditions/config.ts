import type { VulnerabilityModuleConfig } from '../types';
import { EXCEPTIONAL_CONDITIONS_ACTIONS } from './animationMapping';
import {
  EXCEPTIONAL_CONDITIONS_CODE,
  EXCEPTIONAL_CONDITIONS_PRESETS,
  EXCEPTIONAL_CONDITIONS_QUIZ,
  EXCEPTIONAL_CONDITIONS_SECTIONS,
  EXCEPTIONAL_CONDITIONS_THREE_LEVEL,
} from './content';
import { EXCEPTIONAL_CONDITIONS_TIMELINE } from './timeline';

export const exceptionalConditionsModule: VulnerabilityModuleConfig = {
  id: 'exceptional-conditions',
  owaspCode: 'A10:2025',
  title: 'Mishandling of Exceptional Conditions',
  tagline: 'Fail-open catches, partial writes, and unhandled crash paths',
  description:
    'Explore the new OWASP A10:2025 category: watch how an unhandled null/timeout crash swings open a fail-open gate and corrupts ledger state—and how circuit breakers and fail-closed atomic rollbacks keep systems safe.',
  defaultGlbPath: '/models/exceptional-conditions.glb',
  expectedObjects: [
    { objectName: 'Caller_Client', displayName: 'Legitimate Caller', role: 'Standard Order Client', tier: 'Client', accent: 'blue', relevance: 'Submits normal valid checkout requests.', securityNotes: ['Receives reliable responses without collateral corruption.'] },
    { objectName: 'Chaos_Attacker', displayName: 'Chaos Input Attacker', role: 'Edge-Case Tester', tier: 'Client', accent: 'amber', relevance: 'Sends null, NaN, and timeout triggers to induce crashes.', securityNotes: ['Blocked by strict schema validation and fail-closed gates.'] },
    { objectName: 'Payment_Auth_Router', displayName: 'Auth & Payment Router', role: 'Service Orchestrator', tier: 'Application', accent: 'blue', relevance: 'Coordinates validation, fraud checks, and commits.', securityNotes: ['Always initialize permissions to false before try blocks.'] },
    { objectName: 'Fail_Open_Gate', displayName: 'Fail-Open Catch Gate', role: 'Faulty Control Path', tier: 'Access Gate', accent: 'amber', relevance: 'Springs open mistakenly when unhandled exceptions occur.', securityNotes: ['Replace fail-open catch branches with deny-by-default.'] },
    { objectName: 'Circuit_Breaker_Engine', displayName: 'Circuit Breaker Engine', role: 'Resilience Relay', tier: 'Identity & Policy', accent: 'cyan', relevance: 'Enforces timeouts, isolation, and atomic DB rollback.', securityNotes: ['Prevents cascading failure across worker pools.'] },
    { objectName: 'Transaction_Ledger_Vault', displayName: 'Atomic Ledger Vault', role: 'Database State', tier: 'Data', accent: 'emerald', relevance: 'Must never persist partial orders on error.', securityNotes: ['Use atomic transactions (`ROLLBACK` on catch).'] },
    { objectName: 'Exception_Storm_Cloud', displayName: 'Exception Storm', role: 'Crash Event Indicator', tier: 'Application', accent: 'red', relevance: 'Signals unhandled throws and downstream timeouts.', securityNotes: ['Catch cleanly without leaking stack details or failing open.'] },
    { objectName: 'Crash_Trigger_Payload', displayName: 'Malformed Edge Payload', role: 'Input Capsule', tier: 'Transport', accent: 'amber', relevance: 'Carries valid values or crash triggers (`null / timeout`).', securityNotes: ['Reject early with strict boundary validation.'] },
    { objectName: 'Fail_Closed_Barrier', displayName: 'Fail-Closed Barrier', role: 'Safety Bulkhead', tier: 'Perimeter', accent: 'emerald', relevance: 'Locks tight on any crash returning safe HTTP 503.', securityNotes: ['Zero unauthorized passage during outages or crashes.'] },
  ],
  actions: EXCEPTIONAL_CONDITIONS_ACTIONS,
  timelineEvents: EXCEPTIONAL_CONDITIONS_TIMELINE,
  educationalSections: EXCEPTIONAL_CONDITIONS_SECTIONS,
  threeLevelGuide: EXCEPTIONAL_CONDITIONS_THREE_LEVEL,
  codeComparison: EXCEPTIONAL_CONDITIONS_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'breaker', label: 'Breaker & Gate', position: [5.5, 5.5, 9.5], target: [2.0, 1.4, 1.5] },
    { id: 'vault', label: 'Ledger Vault', position: [0, 6.2, 11.0], target: [0, 1.4, 5.5] },
  ],
  quiz: EXCEPTIONAL_CONDITIONS_QUIZ,
  inSceneHotspots: [
    { id: 'exc-hs-1', objectName: 'Caller_Client', offset: [0, 2.5, 0], label: 'Normal Tx', tone: 'blue', actionId: 'normal-tx' },
    { id: 'exc-hs-2', objectName: 'Chaos_Attacker', offset: [0, 2.5, 0], label: 'Trigger Crash', tone: 'amber', actionId: 'unhandled-crash' },
    { id: 'exc-hs-3', objectName: 'Fail_Open_Gate', offset: [0, 2.8, 0], label: 'Fail Open', tone: 'red', actionId: 'fail-open-impact' },
    { id: 'exc-hs-4', objectName: 'Circuit_Breaker_Engine', offset: [0, 2.7, 0], label: 'Fail Closed', tone: 'emerald', actionId: 'fail-closed-fix' },
    { id: 'exc-hs-5', objectName: 'Transaction_Ledger_Vault', offset: [0, 2.7, 0], label: 'Test Safe', tone: 'cyan', actionId: 'verify-resilient' },
  ],
  codeExecutionPresets: EXCEPTIONAL_CONDITIONS_PRESETS,
};
