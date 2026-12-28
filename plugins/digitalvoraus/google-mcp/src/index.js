import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { StdioServerTransport } from "@modelcontextprotocol/sdk/server/stdio.js";
import { loadCredentials, login } from "./auth.js";
import { readTools, writeTools } from "./tools.js";

async function serve() {
  const server = new McpServer({ name: "digitalvoraus-google", version: "1.0.0" });
  const add = (tools, readOnlyHint) => {
    for (const [name, t] of Object.entries(tools)) {
      server.registerTool(
        name,
        {
          description: t.description,
          inputSchema: t.schema,
          annotations: { readOnlyHint, destructiveHint: Boolean(t.destructive), openWorldHint: true },
        },
        async (args) => {
          try {
            return { content: [{ type: "text", text: JSON.stringify(await t.run(args)) }] };
          } catch (e) {
            return { isError: true, content: [{ type: "text", text: e.message }] };
          }
        },
      );
    }
  };
  add(readTools, true);
  if (loadCredentials()?.write) add(writeTools, false);
  await server.connect(new StdioServerTransport());
}

async function main() {
  const [cmd, ...args] = process.argv.slice(2);
  if (!cmd) return serve();
  const file = args.find((a) => !a.startsWith("--"));
  if (cmd !== "auth" || !file) throw new Error("Aufruf: node server.cjs auth <client_secret.json> [--write]");
  await login(file, args.includes("--write"));
}

main().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
