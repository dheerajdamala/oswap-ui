import type { ModuleActionSpec } from '../types';

export const LOGGING_ALERTING_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-audited',
    label: 'Audited Activity',
    shortLabel: 'Audited Log',
    expectedClipName: 'Normal_Audited_Activity',
    description:
      'Normal API_Backend_Hall request pulses cleanly through Log_Collector_Engine and records safely in Audit_Ledger_Archive.',
    tone: 'blue',
    sceneSectionId: 'log-intro',
  },
  {
    id: 'silent-probes',
    label: 'Silent Brute Probes',
    shortLabel: 'Silent Probe',
    expectedClipName: 'Silent_Intrusion_Probes',
    description:
      'Log_Collector_Engine is turned OFF; Probing_Attacker repeatedly hammers API_Backend_Hall while SOC_Analyst_Station sees zero alerts.',
    tone: 'amber',
    sceneSectionId: 'log-vectors',
  },
  {
    id: 'undetected-breach',
    label: 'Undetected Vault Breach',
    shortLabel: 'Blind Breach',
    expectedClipName: 'Undetected_Vault_Breach',
    description:
      'Probing_Attacker drains Sensitive_Vault quietly with zero SIEM_Alert_Tower warnings or SOC visibility.',
    tone: 'red',
    sceneSectionId: 'log-impact',
  },
  {
    id: 'siem-alert-fix',
    label: 'Enable SIEM & Alerts',
    shortLabel: 'Arm SIEM',
    expectedClipName: 'SIEM_Alerting_Fix',
    description:
      'Structured JSON logging powers up Log_Collector_Engine, arms SIEM_Alert_Tower siren, and illuminates SOC_Analyst_Station.',
    tone: 'emerald',
    sceneSectionId: 'log-prevention',
  },
  {
    id: 'verify-detection',
    label: 'Test Active Detection',
    shortLabel: 'Test Siren',
    expectedClipName: 'Verified_Active_Detection',
    description:
      'Repeated probe immediately lights SIEM_Alert_Tower, alerts SOC_Analyst_Station, and slams shut Incident_Response_Gate.',
    tone: 'cyan',
    sceneSectionId: 'log-prevention',
  },
];
