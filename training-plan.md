# Vibecoding for Everyone - Training Plan

## How It Works

This program redefines how technical learning is delivered.

The curriculum is fully modular. **1 module = 1 actionable skill**, acquired through a single interactive chat session with an AI agent. The agent walks you through scripts, hands-on exercises, theory, asks verification questions, and helps you adapt each solution to your specific environment. Every module serves as a self-contained reference — a concrete skill with the supporting code around it.

The content is based on real-world experience from production projects, combined with best practices refined through the vibecoding for everyone program. New modules are added on a regular basis.

> This format is the result of 2.5 years of experimentation. Your feedback is highly valued and directly contributes to its improvement.

---

## Course Philosophy

This training is highly practical. Each module provides a new actionable skill that participants can immediately apply to their work. The progression builds from basic setup to advanced integration, enabling participants to go from zero to building functional prototypes with AI assistance.

---

## 🚀 [How to Start](quickstart.md)

---

## Hands-on Project

After completing all modules, participants will build a complete application that demonstrates:
- Web interface
- Automation scripts
- MCP integration
- Proper version control
- Quality assurance

**Expected Duration:** 1 module = ~15min, overall 4-6 hours  
**Evaluation:** AI-powered automated assessment

---

## Module Sequence

1. [Installing VSCode + GitHub Copilot](modules/010-installing-vscode-github-copilot/about.md) - Set up your first AI coding environment
1. [Installing Cursor](modules/020-installing-cursor/about.md) - Set up alternative AI-native IDE
1. [Downloading Course Materials](modules/025-downloading-course-materials/about.md) - Download and set up the course repository locally
1. [Model Selection](modules/030-model-selection/about.md) - Choose the right AI model for your task
1. [Choosing Prompt Language & Freewriting](modules/032-what-language-to-choose-freewriting/about.md) - Pick your prompt language consciously and use freewriting to produce long prompts at max speed
1. [Visual Context with Screenshots](modules/035-visual-context-screenshots/about.md) - Share screenshots with AI for accurate visual guidance
1. [Agent Mode & AI Mechanics](modules/040-agent-mode-under-the-hood/about.md) - Understand how AI coding assistants work
1. [Effective Prompting](modules/050-effective-prompting-without-arguing/about.md) - Iterate prompts instead of arguing with AI
1. [Clarifying Requirements with AI](modules/055-clarifying-requirements-before-start/about.md) - Ask AI questions when starting unclear tasks
1. [Prompt Engineering Toolkit](modules/056-prompt-engineering-toolkit/about.md) - Apply 15 prompting techniques to unlock deeper AI responses from a blank chat
1. [Agent Memory Management](modules/057-agent-memory-management/about.md) - Use todo lists to give AI agents persistent memory for complex tasks
1. [Workspace Kickoff with Iterative Prompt](modules/058-workspace-kickoff-iterative-prompt/about.md) - Create a kickoff prompt file that grows with UPD blocks as your investigation evolves
1. [Version Control with Git](modules/060-version-control-git/about.md) - Track changes with baby steps approach
1. [Debugging AI-Generated Code](modules/064-debugging-ai-generated-code/about.md) - Break the infinite error loop with a systematic debugging workflow
1. [Custom Instructions](modules/070-custom-instructions/about.md) - Create instructions for AI assistants
1. [Shared Instructions & Team Conventions](modules/075-shared-instructions-team-conventions/about.md) - Scale personal instructions to your whole team via Git
1. [Advanced Skills Management System](modules/076-skills-management-system/about.md) - Build a centralized AI skills repository with CLI tooling, sparse checkout, and team governance workflows
1. [Learning from Hallucinations](modules/080-learning-from-hallucinations/about.md) - Use AI mistakes to improve instructions
1. [AI Cost Optimization & Token Economics](modules/083-ai-cost-optimization/about.md) - Understand token economics and reduce AI costs for your team *(optional — for team leads and managers)*
1. [Copilot Usage Telemetry — Credit & Token Tracking](modules/084-copilot-usage-telemetry/about.md) - Pull Copilot credit/quota and token-usage stats from the internal API and session logs, no screenshots
1. [Evaluating AI Output Quality](modules/085-evaluating-ai-output-quality/about.md) - Score and validate AI responses with a systematic quality framework
1. [IDE Workspace as Knowledge Base](modules/088-ide-workspace-as-knowledge-base/about.md) - Use workspace folders + AI chat to analyze documents without building a RAG pipeline
1. [AI Skills - Context, Tools & Memory](modules/090-ai-skills-tools-creation/about.md) - Understand AI's eyes, hands, and memory
1. [CLI Snapshot Testing with Docker](modules/091-cli-testing/about.md) - Test any CLI tool with golden Markdown snapshots and Docker, inspired by Approval Tests
1. [Kata — Building Calculation Skills](modules/092-kata-calculation-skills/about.md) - Build fluency by repeating a deterministic skill-creation loop across multiple calculation themes
1. [Model Context Protocol (MCP)](modules/100-mcp-model-context-protocol/about.md) - Connect AI to any data source
1. [CLI: Command Line Interface](modules/103-cli-command-line-interface/about.md) - Call REST APIs directly from terminal, bypass LLM for deterministic, token-efficient execution without hallucination risk
1. [Port Existing Code into Skills](modules/104-port-to-skills/about.md) - Convert any backend service into a portable CLI tool and package it as a reusable AI Skill
1. [MCP GitHub Integration](modules/105-mcp-github-integration-issues/about.md) - Manage GitHub issues as backlog through AI
1. [Building Custom MCP Servers with FastMCP](modules/106-fastmcp-custom-mcp-server/about.md) - Wrap any self-hosted REST API in a secure FastMCP server and connect it to your IDE
1. [MCP Image Viewer Tool in PowerShell](modules/107-mcp-image-viewer/about.md) - Build a PowerShell MCP server that returns local images as base64 content so AI can analyze filesystem images
1. [Token & API Key Management](modules/108-token-api-key-management/about.md) - Manage secrets safely with .env files and prevent credential leaks
1. [Development Environment Setup](modules/110-development-environment-setup/about.md) - Install essential tools for vibecoding
1. [Rapid Prototyping with SpecKit](modules/120-rapid-poc-prototyping-with-speckit/about.md) - Build a spec-driven PoC from idea to working full-stack prototype using SpecKit methodology
1. [SpecKit for Legacy Projects](modules/125-speckit-legacy-project-documentation/about.md) - Reverse-document an existing codebase with SpecKit and manage it with spec-driven workflow going forward
1. [AI-Assisted Refactoring](modules/126-ai-assisted-refactoring/about.md) - Clean up AI-generated code with incremental, Git-backed refactoring passes
1. [Database Schema Design with AI](modules/128-database-schema-design-with-ai/about.md) - Design SQL schemas, generate migrations, and write queries through AI conversation
1. [QA with Chrome DevTools MCP](modules/130-chrome-devtools-mcp-qa-emulation/about.md) - Test web applications with AI assistance
1. [AI-Assisted Test Generation & Snapshot Testing](modules/132-ai-assisted-test-generation/about.md) - Generate unit tests and use Git diff as your regression assertion engine
1. [AI Code Security Review](modules/134-ai-code-security-review/about.md) - Find and fix OWASP vulnerabilities in AI-generated code with a reusable review instruction
1. [Advanced MCP Integration](modules/140-advanced-mcp-integration-in-poc/about.md) - Add MCP interface to your application
1. [GitHub Coding Agent Delegation](modules/150-github-coding-agent-delegation/about.md) - Delegate tasks to GitHub agent for autonomous PR creation
1. [AI-Assisted Code Review](modules/152-ai-assisted-code-review/about.md) - Review AI-generated pull requests effectively with structured AI-assisted feedback
1. [CI/CD Pipeline with AI Agents](modules/155-cicd-pipeline-with-ai-agents/about.md) - Automate testing and quality gates with GitHub Actions for AI-generated code
1. [Bulk File Processing with AI](modules/160-bulk-file-processing-with-ai/about.md) - Process multiple files efficiently with AI agent automation
1. [Elitea Platform MCP Integration](modules/165-elitea-platform-mcp-integration/about.md) - Connect to Elitea platform and manage AI agents through MCP from VS Code
1. [Elitea Remote MCP — HTTP Integration](modules/168-elitea-remote-mcp-http-integration/about.md) - Configure Remote MCP servers on Elitea to connect cloud services (GitHub, Atlassian) via HTTP without local installation
1. [DIAL API Key and cURL Access](modules/170-dial-api-key-curl-access/about.md) - Get DIAL API key and test with cURL requests
1. [DIAL Integration with Python and Langchain](modules/180-dial-langchain-python-integration/about.md) - Build AI applications with Python, langchain, and virtual environments
1. [Prompt Templates for Dynamic Queries](modules/185-prompt-templates-dynamic-queries/about.md) - Create reusable parameterized prompts for scalable AI applications
1. [Structured Output & JSON Mode](modules/187-structured-output-json-mode/about.md) - Get reliable JSON from any LLM using Pydantic schemas and Langchain output parsers
1. [RAG: Document Question Answering](modules/190-rag-document-question-answering/about.md) - Build retrieval-augmented generation systems for factual AI responses
1. [LangGraph & Advanced Agent Frameworks](modules/193-langgraph-advanced-agent-frameworks/about.md) - Build stateful multi-agent pipelines with conditional routing, persistence, and human-in-the-loop using LangGraph
1. [Multi-Agent Orchestration](modules/195-multi-agent-orchestration/about.md) - Coordinate specialised AI agents for higher-quality results than single-agent work
1. [Reverse Engineering Project Knowledge](modules/196-reverse-engineering-project-knowledge/about.md) - Extract project conventions and instructions from existing issue + commit diff pairs using the text-triangle principle
1. [Onboarding New Team Members with AI](modules/197-onboarding-new-team-members-with-ai/about.md) - Set up AI-powered codebase Q&A so new joiners are productive from day one
1. [AI for Data Analysis & Reporting](modules/200-ai-data-analysis-reporting/about.md) - Analyse CSV data and generate executive reports through AI conversation
1. [AI Study Buddy — Learning New Tech](modules/220-ai-study-buddy-learning-new-tech/about.md) - Use AI as a structured learning partner to rapidly understand any unfamiliar technology through the Feynman method
1. [Creating Training Modules from Articles](modules/230-creating-training-modules-from-articles/about.md) - Transform any article or resource into a structured, course-quality training module using AI agent
1. [Engineering Career Evolution with AI](modules/240-engineering-career-evolution-with-ai/about.md) - Reframe AI disruption as a career accelerator, build a personal evolution plan from coder to agent team lead, and develop a daily AI delegation habit with lightweight verification
1. [Export Chat Session](modules/250-export-chat-session/about.md) - Extract, preserve, and share AI chat sessions for knowledge retention and team collaboration
1. [DMtools — Agent Skill & Automation Catalog](modules/300-dmtools-agent-skill/about.md) - Install the DMtools agent skill, explore 152+ tools across 16 integrations, and choose your first automation task
1. [OpenClaw — AI Personal Assistant Platform](modules/350-openclaw-ai-personal-assistant/about.md) - Install OpenClaw, connect an AI model, and chat with your assistant from browser, Telegram, or any messaging app
1. [Installing mcpyrex — MCP Python Toolbox](modules/400-installing-mcpyrex-mcp-python-toolbox/about.md) - Install mcpyrex MCP server with 30+ Python/Langchain tools, verify connection with GitHub Copilot, and run your first deterministic tool
1. [Cookie Grabber — Secure API Calls with Browser Cookies](modules/465-cookie-grabber-secure-api-calls/about.md) - Build a Dockerized pipeline (Chrome extension + WebSocket server + CLI) that lets the AI agent call cookie-protected internal APIs without ever seeing the cookies (AES-256-GCM, PBKDF2)
1. [Jira CLI Access via MCPyrex Python Script](modules/470-jira-cli-access/about.md) - Build a Python CLI for Jira, create a scoped API token with expiry and IP restriction, use VPN, and register it as an AI agent skill
1. [AI Workflow Decision Guide — Daily Tasks with the Right Tools](modules/500-ai-workflow-decision-guide/about.md) - Know exactly which AI tools to use, when to use them, and how to combine them for any daily development task
1. [Microsoft Teams AI Chat Summarizer](modules/600-teams-ai-chat-summarizer/about.md) - Build a Dockerized Python app that authenticates to Entra ID, reads Teams chats via Microsoft Graph, summarizes them with an LLM, and posts back to a dedicated chat
1. [Microsoft Teams Meeting Transcription](modules/620-meeting-transcription/about.md) - Convert Teams meeting `.docx` transcripts to clean text with optional speaker anonymization, ready for LLM summarization
1. [WinAPI MCP Toolbox — Give the Agent Hands and Eyes on Windows](modules/650-winapi/about.md) - Install a self-contained Python MCP server that exposes WinAPI screenshots, mouse/keyboard control, and clipboard access so the agent can drive your desktop
1. [Windows 11 Pro Hyper-V VM with GitHub Copilot](modules/700-copilot-inside-vm/about.md) - Build an isolated Windows AI-development VM with an encrypted host workspace shared through VMConnect
1. [Course Feedback & Completion](modules/900-course-feedback-and-completion/about.md) - Reflect on your learning journey, provide detailed feedback, and send it to the course author

---

## Learning Path

```
Setup → Understanding → Techniques → Tools → Integration → Project
```

Each module builds on previous ones, creating a complete skill set for effective vibecoding.
