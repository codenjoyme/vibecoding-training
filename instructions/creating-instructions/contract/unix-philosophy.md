- **Unix Philosophy for Dark Factory Tools, Skills, and Bricks**

- **Purpose:** Build small, clear, composable capabilities that solve a focused problem well and remain useful beyond the first request.
- **Required use:** Read and apply this checklist before creating or materially changing a tool, executable script, skill, Brick, or temporary scaffolding. Do not bypass it because the requested change looks small.

- **McIlroy principles**
  + Give each utility one focused responsibility and make it do that responsibility well.
  + Design utilities to cooperate; make one capability's output or API a practical input to another.
  + Prefer clear, human-inspectable text streams when a text interface is the appropriate universal boundary.
  + Build a working prototype early, then improve it or discard only what has proven unnecessary.

- **Operational rules**
  + **Modularity:** Keep parts small and connect them through clean, explicit interfaces.
  + **Clarity:** Prefer readable code and predictable behavior over cleverness.
  + **Composition:** Expose outputs, APIs, and CLI contracts that other tools can use without parsing hidden state.
  + **Separation:** Keep policy, configuration, transport, and mechanism distinct.
  + **Simplicity:** Add complexity only when a concrete requirement needs it.
  + **Parsimony:** Do not build a large program when a composition of focused utilities is enough.
  + **Transparency:** Make inputs, outputs, failures, and control flow easy to inspect while debugging.
  + **Robustness:** Treat simplicity and transparency as prerequisites for reliable behavior.
  + **Representation:** Put variable knowledge in data and configuration rather than hard-coding it into control flow.
  + **Least surprise:** Match established repository conventions and ordinary operator expectations.
  + **Silence:** Emit output only when it is useful; successful non-interactive commands should stay concise.
  + **Early failure:** Validate inputs at the boundary and report actionable errors as soon as a condition is known.
  + **Optimization:** Make the working model correct before optimizing it.
  + **Diversity:** Do not assume a single tool, implementation, or integration path is universally correct.
  + **Extensibility:** Leave a small, intentional configuration surface for likely variation without inventing speculative frameworks.

- **Reuse decision before writing Python or another executable tool**
  + Search the relevant Bricks and skills for an existing script, library API, CLI, or shared workflow that already provides the needed logic.
  + When a reusable candidate is found, show the operator the candidate and ask whether to create an explicit relationship between the affected Bricks or skills before duplicating or importing it.
  + Record an approved relationship through the repository's existing dependency or cross-link conventions; do not create hidden coupling.
  + When no suitable implementation exists, create a focused unit with a meaningful reusable boundary instead of one-off, request-shaped code.
  + Prefer a small library function or module plus a thin CLI wrapper when both programmatic and operator use are valuable.

- **Configuration and interface rules**
  + Expose the minimum parameters needed to configure meaningful variation in behavior, paths, input, output, and operational mode.
  + Do not hard-code a value that a caller or operator should be able to supply through an established argument, config, environment, or data interface.
  + Keep defaults safe, explicit, and documented; validate supplied values before executing side effects.
  + Prefer structured parsers and data formats where the repository or standard toolchain provides them; do not replace them with fragile string handling.
  + Preserve stable output and exit-code contracts so utilities can be composed and snapshot-tested.

- **Scaffolding and experiments**
  + Keep scaffolding and experimental mini-tools unless the operator explicitly asks to remove them.
  + Apply this philosophy to every temporary tool: one focused purpose, visible inputs and outputs, minimal configuration, and a reusable shape where practical.
  + Let the operator decide later whether a temporary tool remains, evolves into a supported payload, or is removed.

- **Skill boundary**
  + Put a supporting executable sub-script in the owning skill or Brick's `scripts/` directory by default.
  + Create a skill inside another skill only when the operator explicitly asks to package that sub-script as a new skill.
  + Use an explicit nested-skill boundary only when it provides a distinct reusable workflow, documentation surface, or asset set; never create one merely to hold a single helper.

- **Completion check**
  + Confirm that the implementation reuses an existing capability or explains why a new focused abstraction is justified.
  + Confirm that configuration is minimal but sufficient and that behavior-critical values are not needlessly hard-coded.
  + Confirm that dependencies, cross-links, tests, and documentation make composition visible to future operators and agents.