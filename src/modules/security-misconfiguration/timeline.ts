import type { TimelineEvent } from '../types';

export const SECURITY_MISCONFIGURATION_TIMELINE: TimelineEvent[] = [
  // 1. Default_Insecure_Setup
  {
    id: 'misconf-def-1',
    actionId: 'default-setup',
    timestampSec: 0.0,
    endTimestampSec: 3.5,
    title: 'Factory Defaults Left Turned On',
    caption:
      'Admin_User configures Web_App_Server quickly, leaving default passwords, debug mode, and public storage switches ON.',
    highlightObjects: ['Admin_User', 'Configuration_Panel'],
    httpRequest: {
      method: 'CONFIG',
      endpoint: 'DEBUG=true | PASS=admin/1234',
      actor: 'Admin_User',
      sessionUser: 'Default Template',
      status: 'MISCONFIGURED',
      statusTone: 'warn',
    },
  },
  {
    id: 'misconf-def-2',
    actionId: 'default-setup',
    timestampSec: 3.5,
    endTimestampSec: 7.5,
    title: 'Cloud Storage Bucket Left Public',
    caption:
      'Cloud_Storage_Bucket displays an open orange warning ring because public read access was never disabled.',
    highlightObjects: ['Web_App_Server', 'Cloud_Storage_Bucket'],
  },

  // 2. Default_Credentials_Access
  {
    id: 'misconf-cred-1',
    actionId: 'default-creds',
    timestampSec: 0.0,
    endTimestampSec: 3.2,
    title: 'Attacker Tests Default Credentials',
    caption:
      'Attacker sends Request_Probe with factory credentials admin/1234 toward Admin_Console_Door.',
    highlightObjects: ['Attacker', 'Request_Probe', 'Admin_Console_Door'],
    httpRequest: {
      method: 'POST',
      endpoint: '/admin/login (admin/1234)',
      actor: 'Attacker',
      sessionUser: 'Factory Default Key',
      status: 'TRYING DEFAULT',
      statusTone: 'warn',
    },
  },
  {
    id: 'misconf-cred-2',
    actionId: 'default-creds',
    timestampSec: 3.2,
    endTimestampSec: 7.5,
    title: 'Admin Door Swings Open',
    caption:
      'Because default credentials were never changed, Admin_Console_Door opens wide without resistance.',
    highlightObjects: ['Admin_Console_Door', 'Web_App_Server', 'Sensitive_Config_Vault'],
    httpRequest: {
      method: 'POST',
      endpoint: '/admin/login',
      actor: 'Attacker',
      sessionUser: 'role=superadmin',
      status: '200 UNLOCKED',
      statusTone: 'danger',
    },
  },

  // 3. Error_Stack_Exposure
  {
    id: 'misconf-err-1',
    actionId: 'error-exposure',
    timestampSec: 0.0,
    endTimestampSec: 3.5,
    title: 'Verbose Debug Screen Pops Up',
    caption:
      'Triggering an unexpected error pops open Debug_Error_Screen, exposing internal stack traces and .env secrets.',
    highlightObjects: ['Debug_Error_Screen', 'Sensitive_Config_Vault'],
    httpRequest: {
      method: 'GET',
      endpoint: '/debug/trace',
      actor: 'Attacker',
      sessionUser: 'NODE_ENV=development',
      status: '500 STACK LEAK',
      statusTone: 'danger',
      bodyPreview: '{"DB_PASS":"prod_secret_99","stack":"/srv/app/db.ts:42"}',
    },
  },
  {
    id: 'misconf-err-2',
    actionId: 'error-exposure',
    timestampSec: 3.5,
    endTimestampSec: 7.5,
    title: 'Secrets Travel Back to Attacker',
    caption:
      'Sensitive database passwords and environment paths travel directly back to Attacker.',
    highlightObjects: ['Request_Probe', 'Attacker'],
  },

  // 4. Hardened_Configuration
  {
    id: 'misconf-hard-1',
    actionId: 'harden-config',
    timestampSec: 0.0,
    endTimestampSec: 4.5,
    title: 'Flipping All 3 Switches to Safe',
    caption:
      'Admin flips Configuration_Panel switches: unique MFA credentials, DEBUG=false, and private Cloud_Storage_Bucket.',
    highlightObjects: ['Admin_User', 'Configuration_Panel'],
    httpRequest: {
      method: 'PATCH',
      endpoint: 'NODE_ENV=production | PUBLIC=false',
      actor: 'Admin_User',
      sessionUser: 'Hardening Checklist',
      status: 'HARDENED',
      statusTone: 'ok',
    },
  },
  {
    id: 'misconf-hard-2',
    actionId: 'harden-config',
    timestampSec: 4.5,
    endTimestampSec: 7.5,
    title: 'Purple Hardening Shield Deployed',
    caption:
      'Security_Hardening_Shield locks Admin_Console_Door and seals Cloud_Storage_Bucket.',
    highlightObjects: ['Security_Hardening_Shield', 'Cloud_Storage_Bucket'],
  },

  // 5. Verified_Hardened_Access
  {
    id: 'misconf-ver-1',
    actionId: 'verify-hardened',
    timestampSec: 0.0,
    endTimestampSec: 4.0,
    title: 'Default Login Blocked by Shield',
    caption:
      'Attacker retries admin/1234 and /debug, but bounces off Security_Hardening_Shield with a clean generic 403/404.',
    highlightObjects: ['Attacker', 'Security_Hardening_Shield'],
    httpRequest: {
      method: 'POST',
      endpoint: '/admin/login',
      actor: 'Attacker',
      sessionUser: 'Blocked',
      status: '403 FORBIDDEN',
      statusTone: 'blocked',
    },
  },
  {
    id: 'misconf-ver-2',
    actionId: 'verify-hardened',
    timestampSec: 4.0,
    endTimestampSec: 7.5,
    title: 'Admin Accesses Hardened Server Safely',
    caption:
      'Admin_User connects securely using rotated credentials while internal errors remain hidden.',
    highlightObjects: ['Admin_User', 'Web_App_Server'],
  },
];
