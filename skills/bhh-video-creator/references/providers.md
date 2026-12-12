# Provider discovery (not a certified integration list)

Native image/video generation tools in the host take precedence when appropriate. For external services, discover actual connected tools or consult official current documentation; examples below are candidate families, not bundled API adapters or guarantees of free credits.

| Category | Candidates | Verify before use |
| --- | --- | --- |
| Hosted image | OpenAI image tools, Google Gemini/Imagen, Adobe Firefly, FLUX via authorized hosting | edit/reference support, alpha, terms, cost |
| Local image | ComfyUI, Stable Diffusion, FLUX variants | installed models, GPU/RAM, model licenses |
| Hosted video | Google Veo, Runway, Kling, Luma, Higgsfield, HeyGen, Pika, fal, Replicate | actual model access, duration, audio, rate limits and cost |
| Local video | ComfyUI with Wan or other compatible video models | hardware, workflow, license, dependencies |
| Assembly | FFmpeg/ffprobe | executable availability and codecs |

For ChatGPT discover native tools and connected apps. For Codex, Claude Code, Gemini CLI, Cursor, Kiro, Antigravity and other agents inspect the host's current skill discovery mechanism and MCP/API permissions. A shared SKILL.md does not grant tool access. Where native skills are unsupported, provide the instructions manually. Never label an agent integration verified without a recorded real run. The bundled scripts operate on local files and do not call paid services.
