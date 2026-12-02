import type { VulnerabilityModuleConfig } from '../types';
import { LOGGING_ALERTING_ACTIONS } from './animationMapping';
import {
  LOGGING_ALERTING_CODE,
  LOGGING_ALERTING_PRESETS,
  LOGGING_ALERTING_QUIZ,
  LOGGING_ALERTING_SECTIONS,
  LOGGING_ALERTING_THREE_LEVEL,
} from './content';
import { LOGGING_ALERTING_TIMELINE } from './timeline';

export const loggingAlertingFailuresModule: VulnerabilityModuleConfig = {
  id: 'logging-alerting-failures',
  owaspCode: 'A09:2025',
  title: 'Security Logging & Alerting Failures',
  tagline: 'Blind spots, silent breaches, and missing SIEM detection',
  description:
    'Watch how unlogged login failures let attackers silently probe and drain Sensitive_Vault without alerts—and how structured JSON audit logs, PII redaction, and SIEM sirens trigger instant containment.',
  defaultGlbPath: '/models/logging-alerting-failures.glb',
  expectedObjects: [
    { objectName: 'Probing_Attacker', displayName: 'Silent Prober', role: 'Intruder', tier: 'Client', accent: 'amber', relevance: 'Scans and brute-forces endpoints quietly.', securityNotes: ['Detected via rate/failure anomaly alerting.'] },
    { objectName: 'SOC_Analyst_Station', displayName: 'SOC Analyst Station', role: 'Monitoring Team', tier: 'Client', accent: 'blue', relevance: 'Displays real-time SIEM alerts when properly wired.', securityNotes: ['Blind if application emits no security events.'] },
    { objectName: 'API_Backend_Hall', displayName: 'API Backend Hall', role: 'Application Server', tier: 'Application', accent: 'blue', relevance: 'Must log auth, authz, and export events.', securityNotes: ['Attach correlation IDs across services.'] },
    { objectName: 'Sensitive_Vault', displayName: 'Sensitive Data Vault', role: 'Protected Assets', tier: 'Data', accent: 'blue', relevance: 'At risk of silent exfiltration without alerting.', securityNotes: ['Alert immediately on unusual export volumes.'] },
    { objectName: 'Log_Collector_Engine', displayName: 'Log Collector Engine', role: 'Telemetry Pipeline', tier: 'Application', accent: 'cyan', relevance: 'Sanitizes and formats structured JSON logs.', securityNotes: ['Redact passwords, keys, and raw tokens.'] },
    { objectName: 'SIEM_Alert_Tower', displayName: 'SIEM Siren Tower', role: 'Anomaly Detection', tier: 'Identity & Policy', accent: 'red', relevance: 'Correlates bursts and fires real-time alerts.', securityNotes: ['Tune thresholds to prevent alert fatigue.'] },
    { objectName: 'Audit_Ledger_Archive', displayName: 'Append-Only Audit Ledger', role: 'Log Storage', tier: 'Data', accent: 'emerald', relevance: 'Preserves tamper-evident forensic trails.', securityNotes: ['Store off-host with restricted write-only access.'] },
    { objectName: 'Silent_Probe_Packet', displayName: 'Intrusion Probe', role: 'Attack Traffic', tier: 'Transport', accent: 'amber', relevance: 'Repeated failed access attempts crossing wire.', securityNotes: ['Logged and blocked once telemetry is active.'] },
    { objectName: 'Incident_Response_Gate', displayName: 'SOAR Containment Gate', role: 'Automated Defense', tier: 'Perimeter', accent: 'emerald', relevance: 'Automatically blocks offending IPs upon SIEM alert.', securityNotes: ['Triggered within seconds of burst detection.'] },
  ],
  actions: LOGGING_ALERTING_ACTIONS,
  timelineEvents: LOGGING_ALERTING_TIMELINE,
  educationalSections: LOGGING_ALERTING_SECTIONS,
  threeLevelGuide: LOGGING_ALERTING_THREE_LEVEL,
  codeComparison: LOGGING_ALERTING_CODE,
  cameraPresets: [
    { id: 'overview', label: 'Full Diorama', position: [0, 11.4, 18.8], target: [0, 1.0, 0.2] },
    { id: 'siem', label: 'SIEM & Collector', position: [5.8, 5.8, 9.8], target: [4.2, 1.8, 1.0] },
    { id: 'soc', label: 'SOC Analyst', position: [5.2, 4.8, 8.8], target: [5.2, 1.0, -4.8] },
  ],
  quiz: LOGGING_ALERTING_QUIZ,
  inSceneHotspots: [
    { id: 'log-hs-1', objectName: 'API_Backend_Hall', offset: [0, 2.8, 0], label: 'Audited Log', tone: 'blue', actionId: 'normal-audited' },
    { id: 'log-hs-2', objectName: 'Probing_Attacker', offset: [0, 2.5, 0], label: 'Silent Probe', tone: 'amber', actionId: 'silent-probes' },
    { id: 'log-hs-3', objectName: 'Sensitive_Vault', offset: [0, 2.7, 0], label: 'Blind Breach', tone: 'red', actionId: 'undetected-breach' },
    { id: 'log-hs-4', objectName: 'Log_Collector_Engine', offset: [0, 2.7, 0], label: 'Arm SIEM', tone: 'emerald', actionId: 'siem-alert-fix' },
    { id: 'log-hs-5', objectName: 'SIEM_Alert_Tower', offset: [0, 3.8, 0], label: 'Test Siren', tone: 'cyan', actionId: 'verify-detection' },
  ],
  codeExecutionPresets: LOGGING_ALERTING_PRESETS,
};
