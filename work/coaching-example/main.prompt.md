<follow>
iterative-prompt/SKILL.md
</follow>

## UPD1 (tracked: 3e318aae : c8df10e6)

Скажи мне пожлалуйста, что это за проект. 

### RESULT (UPD1)

This is the **Vibecoding for Everyone Training** project: a hands-on, modular course that teaches people how to use AI coding assistants effectively in their work. Each module focuses on one actionable skill and typically includes a short explanation, guided practice, verification questions, and supporting scripts or reference materials.

The repository contains the course content in [modules/](../../modules/), author and agent workflow instructions in [instructions/](../../instructions/), recommended learning paths in [base-course.md](../../base-course.md) and [training-plan.md](../../training-plan.md), and practical experiments or generated artifacts in [work/](../). The project also uses its own AI-assisted workflows, including iterative prompt files, to preserve the reasoning and history behind course changes.

## UPD2 (tracked: 7fec4def : bfdb7fcb)

Отвечай на русском

### RESULT (UPD2)

Режим общения переключён на русский язык. Последующие ответы и результаты будут на русском; содержимое проекта, инструкции и код остаются на английском.

## UPD3 (tracked: e7baecd6 : ebdc1ee8)

Давай сделай мне демку MCP Demo тут прям по всем тулам

### RESULT (UPD3)

Created a reproducible MCP tool-tour demo with echo-server checks, WinAPI inspection and interaction coverage, Chrome DevTools coverage, image loading, and approval boundaries in [mcp-demo.md](mcp-demo.md).

## UPD4 (tracked: 95c65692 : a5f2042c)

Дак запусти тулы, не через терминал а через MCP Call я тебе сделал ихз доступными в контексте

### RESULT (UPD4)

Ran the MCP demo directly through MCP calls: echo, get_time, calculate, WinAPI screen/process/window inspection, UI tree and element lookup, cursor position, window screenshot, Chrome DevTools page listing/snapshot/console/screenshot, image loading, and filesystem list/read. The browser was only `about:blank`, so no navigation or input was performed.

## UPD5 (tracked: e7f1ceab : a57e6f97)

О чем проект вообще? 

### RESULT (UPD5)

**Vibecoding for Everyone** — это практический курс о том, как использовать ИИ-ассистентов в разработке. Цель — научиться не просто просить ИИ написать код, а ставить ему задачи, давать нужный контекст и проверять результат.

Курс разбит на небольшие [модули](../../modules/module-catalog.md): от первых шагов с ассистентом в IDE до работы с Git, отладки, тестирования и подключения инструментов через MCP. В каждом модуле отрабатывается отдельный навык. ИИ-агент может провести тебя по упражнению прямо в IDE.

[Демо MCP](mcp-demo.md) в этой папке — пример такой практики, а не весь проект. Если хочешь попробовать курс, начни с [быстрого старта](../../quickstart.md).

