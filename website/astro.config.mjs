// @ts-check
import starlight from "@astrojs/starlight";
import tailwindcss from "@tailwindcss/vite";
import { defineConfig } from "astro/config";

const base = "/microsoft-agent-framework-workshop";
const repo = "https://github.com/dileepadev/microsoft-agent-framework-workshop";

// Pages of the v1.0 site, so that old links and bookmarks still lead somewhere.
const moved = {
  introduction: "learn/",
  opsagent: "stack/",
  conclusion: "build/practice/",
  presentation: "slides/",
  "getting-started/1-environment-setup": "build/setup/",
  "getting-started/2-github-models-connection": "build/swap-the-model/",
  "getting-started/3-microsoft-agent-framework-agents": "build/first-agent/",
  "getting-started/4-tool-calling": "build/tools-and-docs/",
  "getting-started/5-mcp-integration": "build/tools-and-docs/",
  "getting-started/6-multi-turn-conversations": "build/memory/",
  "getting-started/7-memory-and-persistence": "build/memory/",
  "getting-started/8-workflows": "build/workflow-and-harness/",
  "getting-started/9-chat-user-interface": "build/api-and-clients/",
  "getting-started/10-host-agent": "build/deploy/",
};

export default defineConfig({
  site: "https://dileepadev.github.io",
  base,
  trailingSlash: "always",
  redirects: Object.fromEntries(
    Object.entries(moved).map(([from, to]) => [`/${from}/`, `${base}/${to}`]),
  ),
  vite: { plugins: [tailwindcss()] },
  integrations: [
    starlight({
      title: "Agent Framework Workshop",
      description:
        "One agent core. Swap the model, swap the surface, swap the host. A workshop on Microsoft Agent Framework.",
      logo: { src: "./src/assets/logo.svg", alt: "" },
      favicon: "/favicon.svg",
      social: [{ icon: "github", label: "GitHub", href: repo }],
      customCss: [
        "./src/styles/global.css",
        "@fontsource-variable/inter",
        "@fontsource-variable/jetbrains-mono",
      ],
      sidebar: [
        {
          label: "Learn",
          items: [
            { label: "The idea", slug: "learn" },
            { label: "Agents", slug: "learn/agents" },
            { label: "Tools and MCP", slug: "learn/tools-and-mcp" },
            { label: "Sessions and memory", slug: "learn/memory" },
            { label: "Workflows", slug: "learn/workflows" },
            { label: "The Harness", slug: "learn/harness" },
            { label: "What is new", slug: "learn/whats-new" },
          ],
        },
        {
          label: "Build",
          items: [
            { label: "Overview", slug: "build" },
            { label: "1. Set up", slug: "build/setup" },
            { label: "2. First agent", slug: "build/first-agent" },
            { label: "3. Swap the model", slug: "build/swap-the-model" },
            { label: "4. Tools and docs", slug: "build/tools-and-docs" },
            { label: "5. Memory", slug: "build/memory" },
            { label: "6. Workflow and Harness", slug: "build/workflow-and-harness" },
            { label: "7. API and clients", slug: "build/api-and-clients" },
            { label: "8. Deploy", slug: "build/deploy" },
            { label: "Practice on your own", slug: "build/practice" },
          ],
        },
        {
          label: "Stack",
          items: [
            { label: "Architecture", slug: "stack" },
            { label: "Model providers", slug: "stack/providers" },
            { label: "Free models", slug: "stack/free-models" },
          ],
        },
        {
          label: "Deploy",
          items: [
            { label: "Choose a host", slug: "deploy" },
            { label: "FastAPI Cloud", slug: "deploy/fastapi-cloud" },
            { label: "Render", slug: "deploy/render" },
            { label: "Azure", slug: "deploy/azure" },
            { label: "Foundry Hosted Agents", slug: "deploy/foundry" },
            { label: "The client", slug: "deploy/client" },
            { label: "Troubleshooting", slug: "deploy/troubleshooting" },
          ],
        },
        {
          label: "Presentation",
          items: [{ label: "The slides", slug: "presentation-guide" }],
        },
      ],
    }),
  ],
});
