import type {
  CodeComparisonBlock,
  CodeExecutionPreset,
  EducationalSection,
  QuizQuestion,
  ThreeLevelExplanation,
} from '../types';

export const LOGGING_ALERTING_THREE_LEVEL: ThreeLevelExplanation = {
  simpleTitle: 'A Museum Without Security Cameras or Alarms',
  simpleAnalogy:
    'Even if a vault has strong walls, if all security cameras are unplugged and the alarm bell has no batteries, a burglar can pick locks all night without anyone noticing until weeks later.',
  simpleTakeaway:
    'Always log security events (failed logins, admin edits, access denials) safely, redact secrets, and wire real-time alerts to catch attacks fast.',
  technicalSummary:
    'A09:2025 Security Logging & Alerting Failures occur when auditable events are unlogged, logs omit context or contain unredacted secrets/PII, log inputs aren’t escaped (log injection), or alerts/SIEM monitoring fail to trigger response.',
  technicalMechanics: [
    'Silent authentication and authorization failures mask active brute-force and IDOR scans.',
    'Unstructured console logs containing newlines allow log-forging/CRLFi injection.',
    'Logging raw Authorization headers, passwords, or tokens leaks secrets to log viewers.',
  ],
  developerDetection: [
    'Verify failed login, privilege change, and HTTP 403 paths emit structured audit events.',
    'Check logs for raw passwords, JWTs, or user-controlled strings that inject fake lines.',
  ],
  developerPrevention: [
    'Emit structured JSON audit logs (`timestamp`, `actorId`, `action`, `outcome`, `correlationId`) with PII/token redaction.',
    'Configure SIEM/SOAR threshold alerts for anomalies and forward logs to append-only storage.',
  ],
};

export const LOGGING_ALERTING_PRESETS: CodeExecutionPreset[] = [
  {
    id: 'log-vuln',
    label: 'Vulnerable: Silent Errors & Unredacted PII',
    mode: 'vulnerable',
    actionId: 'silent-probes',
    defaultInput: 'attacker\nFAKE_LOG: admin ok',
    queryTemplate: 'console.log("Failed user=" + "{{INPUT}}") -> Zero SIEM Alerts!',
    lines: [
      {
        lineNumber: 1,
        code: 'if (!ok) return res.status(401).end(); // Silent! No audit record, no alert',
        seekSec: 2.5,
        actionId: 'silent-probes',
        highlightObjects: ['Probing_Attacker', 'SOC_Analyst_Station'],
        variableState: { auditLogged: 'FALSE', socAlerts: '0' },
        explanation: 'SOC_Analyst_Station remains blind while Probing_Attacker runs automated sweeps.',
      },
      {
        lineNumber: 2,
        code: 'console.log(`login body=${JSON.stringify(req.body)}`); // Leaks password & newlines!',
        seekSec: 2.5,
        actionId: 'undetected-breach',
        highlightObjects: ['Log_Collector_Engine', 'Sensitive_Vault'],
        variableState: { piiRedacted: 'FALSE', breachDetected: 'FALSE' },
        explanation: 'Passwords leak into raw text logs while breach proceeds silently.',
      },
    ],
  },
  {
    id: 'log-fixed',
    label: 'Fixed: Structured JSON Audit + SIEM Alert',
    mode: 'fixed',
    actionId: 'siem-alert-fix',
    defaultInput: 'attacker',
    queryTemplate: 'auditLogger.warn({ event: "AUTH_FAIL", user: "{{INPUT}}" }) -> SIEM Siren',
    lines: [
      {
        lineNumber: 1,
        code: 'audit.warn({ event: "AUTH_FAIL", actor: sanitize(id), ip: req.ip, reqId });',
        seekSec: 3.0,
        actionId: 'siem-alert-fix',
        highlightObjects: ['Log_Collector_Engine', 'Audit_Ledger_Archive'],
        variableState: { format: 'STRUCTURED_JSON', secretsRedacted: 'TRUE' },
        explanation: 'Log_Collector_Engine emits clean redacted JSON into Audit_Ledger_Archive.',
      },
      {
        lineNumber: 2,
        code: 'siem.alertIfExceeds("AUTH_FAIL", 5, "1m", () => blockIp(req.ip));',
        seekSec: 3.0,
        actionId: 'verify-detection',
        highlightObjects: ['SIEM_Alert_Tower', 'Incident_Response_Gate'],
        variableState: { siren: 'FLASHING', attackerIp: 'QUARANTINED' },
        explanation: 'SIEM_Alert_Tower alerts SOC_Analyst_Station and slams Incident_Response_Gate shut.',
      },
    ],
  },
];

export const LOGGING_ALERTING_SECTIONS: EducationalSection[] = [
  {
    id: 'log-intro',
    stepNumber: 1,
    title: 'Visibility & Audit Trails',
    subtitle: 'What security events must be recorded',
    summary: 'Authentication attempts, access control denials, high-value data exports, and admin changes need clear audit logs.',
    keyPoints: [{ heading: 'Append-Only Storage', detail: 'Ship logs off-host so attackers cannot erase tracks.' }],
    linkedActionId: 'normal-audited',
  },
  {
    id: 'log-vectors',
    stepNumber: 2,
    title: 'Silent Breaches & Log Hazards',
    subtitle: 'Blind spots, log injection, and leaking tokens',
    summary: 'Missing logs let probes run forever, while careless logging leaks passwords or allows fake log entries.',
    keyPoints: [{ heading: 'Redact Secrets', detail: 'Never log passwords, cookies, or API keys.' }],
    linkedActionId: 'silent-probes',
  },
  {
    id: 'log-prevention',
    stepNumber: 3,
    title: 'SIEM Alerting & Active Response',
    subtitle: 'Turn logs into fast incident detection',
    summary: 'Structured JSON logs combined with anomaly alerts trigger automated containment within seconds.',
    keyPoints: [{ heading: 'Threshold Rules', detail: 'Alert on bursts of 401/403 responses or unexpected exports.' }],
    linkedActionId: 'siem-alert-fix',
  },
];

export const LOGGING_ALERTING_CODE: CodeComparisonBlock = {
  title: 'Silent Console Logging vs Structured Redacted Audit & SIEM Alert',
  language: 'TypeScript',
  vulnerableTitle: 'Vulnerable (Silent Failures & Secret Leaks)',
  vulnerableCode: `if (!valid) return res.status(401).send('denied');
console.log('DEBUG login attempt:', req.body.email, req.body.password);`,
  fixedTitle: 'Secure (Structured JSON + Redaction + Threshold Alert)',
  fixedCode: `if (!valid) {
  auditLog.warn({ event: 'AUTH_FAIL', ip: req.ip, userHash: hashId(req.body.email), traceId: req.id });
  await siem.trackFailureAndBlockIfBurst(req.ip);
  return res.status(401).send('denied');
}`,
};

export const LOGGING_ALERTING_QUIZ: QuizQuestion[] = [
  {
    id: 'q-log-1',
    prompt: 'Which two items should NEVER be written into application audit logs?',
    options: [
      'Timestamps and correlation IDs',
      'Plaintext passwords and raw Bearer/session tokens',
      'HTTP method and status codes',
      'Event names and redacted actor IDs',
    ],
    correctIndex: 1,
    explanation: 'Logging credentials or session tokens turns your log archive into a credential leak.',
  },
];
