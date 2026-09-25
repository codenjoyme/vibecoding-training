# MCP Demo: Tool Tour

This demo is a read-first tour of the MCP tools available in the VS Code session. Run the smoke checks in order, approve only calls whose parameters you understand, and skip tools that would change external state.

## 1. Local echo server

Use the `echo-windows` MCP server from `.vscode/mcp.json`:

1. Call `echo` with `Hello from the MCP demo`.
2. Call `get_time`.
3. Call `calculate` with `42`, `17`, and `multiply`.
4. Chain the tools: echo a start marker, calculate `100 / 4`, then echo a completion marker.

Expected results are an echoed message, a timestamp, `714`, and three successful responses.

## 2. Windows and desktop tools

The `winapi-mcp` server exposes these tools. Start with inspection-only calls:

- `screen_size`
- `list_processes`
- `window_list`
- `window_tree`
- `window_get_rect`
- `get_window_content`
- `mouse_position`
- `find_element`
- `wait_for_window` only with a short timeout and a known window

Use these interaction tools only after checking the target and parameters:

- `window_focus`
- `screenshot_window`
- `screenshot_area`
- `mouse_move`
- `mouse_click`
- `mouse_click_window`
- `mouse_drag`
- `mouse_scroll`
- `send_hotkey`
- `clipboard_get`
- `clipboard_set`
- `click_element`

Smoke test: inspect the screen size, locate the VS Code window, read its bounds, capture a screenshot, and read the current mouse position. Do not click, type, drag, scroll, or change the clipboard unless the operator explicitly approves the exact action.

## 3. Browser DevTools tools

For a browser page already open in Chrome, use the Chrome DevTools MCP tools for observation first:

- `mcp_chrome_devtoo_list_pages`
- `mcp_chrome_devtoo_select_page`
- `mcp_chrome_devtoo_take_snapshot`
- `mcp_chrome_devtoo_list_console_messages`
- `mcp_chrome_devtoo_list_network_requests`
- `mcp_chrome_devtoo_get_css_styles`
- `mcp_chrome_devtoo_get_console_message`
- `mcp_chrome_devtoo_get_network_request`
- `mcp_chrome_devtoo_take_screenshot`

Use `mcp_chrome_devtoo_evaluate_script` only for a read-only expression. The following tools are state-changing or interactive and need an explicit target and approval:

- `mcp_chrome_devtoo_new_page`
- `mcp_chrome_devtoo_navigate_page`
- `mcp_chrome_devtoo_click_element`
- `mcp_chrome_devtoo_hover`
- `mcp_chrome_devtoo_drag`
- `mcp_chrome_devtoo_fill`
- `mcp_chrome_devtoo_fill_form`
- `mcp_chrome_devtoo_type_text`
- `mcp_chrome_devtoo_press_key`
- `mcp_chrome_devtoo_upload_file`
- `mcp_chrome_devtoo_handle_dialog`
- `mcp_chrome_devtoo_close_page`
- `mcp_chrome_devtoo_wait_for`

## 4. Image and file tools

Use `mcp_mcp_image_vie_load_image` on a known local image and verify that the returned image is non-empty. Treat uploads and writes as separate, explicitly approved operations.

## 5. Completion checklist

- Every tool group was discovered by the MCP client.
- Read-only calls returned a result.
- Screenshots or images were inspected for non-empty output.
- No click, typing, navigation, upload, clipboard write, or file mutation was performed without approval.
- Any failed tool call includes its exact error and the next smallest diagnostic step.