import { authenticationFailuresModule } from './authentication-failures/config';
import { brokenAccessControlModule } from './broken-access-control/config';
import { cryptographicFailuresModule } from './cryptographic-failures/config';
import { csrfModule } from './csrf/config';
import { exceptionalConditionsModule } from './exceptional-conditions/config';
import { fileUploadModule } from './file-upload/config';
import { idorModule } from './idor/config';
import { insecureDesignModule } from './insecure-design/config';
import { integrityFailuresModule } from './integrity-failures/config';
import { loggingAlertingFailuresModule } from './logging-alerting-failures/config';
import { pathTraversalModule } from './path-traversal/config';
import { rceModule } from './rce/config';
import { securityMisconfigurationModule } from './security-misconfiguration/config';
import { softwareSupplyChainModule } from './software-supply-chain/config';
import { sqlInjectionModule } from './sql-injection/config';
import { ssrfModule } from './ssrf/config';
import { sstiModule } from './ssti/config';
import { toctouModule } from './toctou/config';
import type { VulnerabilityModuleConfig } from './types';
import { xssModule } from './xss/config';
import { xxeModule } from './xxe/config';

export interface RoadmapModuleEntry {
  id: string;
  owaspCode: string;
  title: string;
  category: 'owasp-top-10' | 'additional-lesson';
  status: 'completed' | 'pending';
  note?: string;
}

/**
 * Complete 20-module OWASP Top 10:2025 + High-Impact Vulnerability interactive 3D registry.
 */
export const REGISTERED_MODULES: VulnerabilityModuleConfig[] = [
  brokenAccessControlModule,
  securityMisconfigurationModule,
  softwareSupplyChainModule,
  cryptographicFailuresModule,
  sqlInjectionModule,
  insecureDesignModule,
  authenticationFailuresModule,
  integrityFailuresModule,
  loggingAlertingFailuresModule,
  exceptionalConditionsModule,
  xssModule,
  csrfModule,
  ssrfModule,
  xxeModule,
  pathTraversalModule,
  idorModule,
  sstiModule,
  rceModule,
  fileUploadModule,
  toctouModule,
];

/**
 * Complete 20-module OWASP 2025 + Supplementary Vulnerability Roadmap.
 */
export const OWASP_2025_ROADMAP: RoadmapModuleEntry[] = [
  { id: 'broken-access-control', owaspCode: 'A01:2025', title: 'Broken Access Control', category: 'owasp-top-10', status: 'completed' },
  { id: 'security-misconfiguration', owaspCode: 'A02:2025', title: 'Security Misconfiguration', category: 'owasp-top-10', status: 'completed' },
  { id: 'software-supply-chain', owaspCode: 'A03:2025', title: 'Software Supply Chain Failures', category: 'owasp-top-10', status: 'completed' },
  { id: 'cryptographic-failures', owaspCode: 'A04:2025', title: 'Cryptographic Failures', category: 'owasp-top-10', status: 'completed' },
  { id: 'sql-injection', owaspCode: 'A05:2025', title: 'Injection (SQL Injection)', category: 'owasp-top-10', status: 'completed' },
  { id: 'insecure-design', owaspCode: 'A06:2025', title: 'Insecure Design', category: 'owasp-top-10', status: 'completed' },
  { id: 'authentication-failures', owaspCode: 'A07:2025', title: 'Authentication Failures', category: 'owasp-top-10', status: 'completed' },
  { id: 'integrity-failures', owaspCode: 'A08:2025', title: 'Software or Data Integrity Failures', category: 'owasp-top-10', status: 'completed' },
  { id: 'logging-alerting-failures', owaspCode: 'A09:2025', title: 'Security Logging & Alerting Failures', category: 'owasp-top-10', status: 'completed' },
  { id: 'exceptional-conditions', owaspCode: 'A10:2025', title: 'Mishandling of Exceptional Conditions', category: 'owasp-top-10', status: 'completed' },

  { id: 'xss', owaspCode: 'Lesson 11', title: 'Cross-Site Scripting (XSS)', category: 'additional-lesson', status: 'completed' },
  { id: 'csrf', owaspCode: 'Lesson 12', title: 'Cross-Site Request Forgery (CSRF)', category: 'additional-lesson', status: 'completed' },
  { id: 'ssrf', owaspCode: 'Lesson 13', title: 'Server-Side Request Forgery (SSRF)', category: 'additional-lesson', status: 'completed' },
  { id: 'xxe', owaspCode: 'Lesson 14', title: 'XML External Entity (XXE)', category: 'additional-lesson', status: 'completed' },
  { id: 'path-traversal', owaspCode: 'Lesson 15', title: 'Directory / Path Traversal', category: 'additional-lesson', status: 'completed' },
  { id: 'idor', owaspCode: 'Lesson 16', title: 'Insecure Direct Object Reference (IDOR)', category: 'additional-lesson', status: 'completed' },
  { id: 'ssti', owaspCode: 'Lesson 17', title: 'Server-Side Template Injection (SSTI)', category: 'additional-lesson', status: 'completed' },
  { id: 'rce', owaspCode: 'Lesson 18', title: 'Remote Code Execution (RCE)', category: 'additional-lesson', status: 'completed' },
  { id: 'file-upload', owaspCode: 'Lesson 19', title: 'File Upload Vulnerabilities', category: 'additional-lesson', status: 'completed' },
  { id: 'toctou', owaspCode: 'Lesson 20', title: 'Race Conditions (TOCTOU)', category: 'additional-lesson', status: 'completed' },
];

export function getModuleById(id: string): VulnerabilityModuleConfig {
  return REGISTERED_MODULES.find((m) => m.id === id) ?? brokenAccessControlModule;
}
