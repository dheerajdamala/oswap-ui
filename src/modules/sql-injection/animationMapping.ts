import type { ModuleActionSpec } from '../types';

export const SQL_INJECTION_ACTIONS: ModuleActionSpec[] = [
  {
    id: 'normal-login',
    label: 'Normal Login',
    shortLabel: 'Normal',
    expectedClipName: 'Normal_Login_Query',
    description: 'Legitimate username "alice" queries only Alice’s single database row.',
    tone: 'cyan',
    sceneSectionId: 'sqli-intro',
  },
  {
    id: 'launch-sqli',
    label: 'Inject SQL Payload',
    shortLabel: 'Inject',
    expectedClipName: 'SQL_Injection_Attack',
    description:
      "String concatenation turns ' OR '1'='1' -- into an always-true SQL AST condition.",
    tone: 'amber',
    sceneSectionId: 'sqli-mechanics',
  },
  {
    id: 'show-db-dump',
    label: 'Show Table Dump',
    shortLabel: 'Dump DB',
    expectedClipName: 'Database_Dump_Impact',
    description: 'All rows (Alice, Bob, Admin) are extracted and exfiltrated to the attacker.',
    tone: 'red',
    sceneSectionId: 'sqli-impact',
  },
  {
    id: 'fix-parameterized',
    label: 'Use Parameterized ($1)',
    shortLabel: 'Fix ($1)',
    expectedClipName: 'Parameterized_Query_Fix',
    description:
      'Prepared statement binds untrusted input strictly as literal data, neutralizing SQL syntax.',
    tone: 'emerald',
    sceneSectionId: 'sqli-prevention',
  },
  {
    id: 'verify-safe-query',
    label: 'Verify Safe Login',
    shortLabel: 'Verify',
    expectedClipName: 'Verified_Safe_Query',
    description: 'Alice logs in cleanly with prepared statement protection active.',
    tone: 'blue',
    sceneSectionId: 'sqli-prevention',
  },
];
