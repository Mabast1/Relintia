import { McpSetupCards } from '@core/component/AI/component/McpSetupCards';
import { BRAND } from '@macro-inc/brand';
import { SettingsPage, SettingsSection } from './primitives';

/**
 * The "MCP server" tab: setup instructions for pointing other agents and MCP
 * clients (Claude Code, Codex, IDEs, ...) at Macro's own MCP server. Managing
 * Macro's outbound connectors lives on the Integrations tab (see
 * `Integrations.tsx`).
 */
export function Agent() {
  return (
    <SettingsPage
      title={`${BRAND.displayName} MCP server`}
      description={`Connect other agents and tools to your ${BRAND.displayName} workspace.`}
    >
      <SettingsSection title="Connect a client">
        <McpSetupCards class="max-w-none" />
      </SettingsSection>
    </SettingsPage>
  );
}
