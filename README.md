# Todo List for [DankMaterialShell](https://github.com/AvengeMedia/DankMaterialShell)

A simple yet elegant todo list widget for your status bar.

## Features

- **Status Bar Widget**: Display pending todo count with visual indicator
  - Horizontal bar: Shows icon and "X Todo" text
  - Vertical bar: Compact icon with count number
- **Priority Levels**: Three priority levels (Low/Medium/High) with color coding
  - 🟢 Low Priority (Green)
  - 🟠 Medium Priority (Orange)
  - 🔴 High Priority (Red)
- **Smart Organization**: Automatic grouping into "Pending" and "Completed" sections
- **Quick Add**: Add new todos with priority selection directly from the popup
- **One-Click Actions**: Toggle completion status or delete todos
- **Persistent Storage**: Todos are automatically saved and restored across sessions
- **Completion Tracking**: View completion timestamp for finished tasks

## Requirements

- **DMS Version**: >= 1.4.0
- **Permissions**: `settings_read`, `settings_write`

## Installation

1. Copy this plugin folder to your DMS plugins directory
2. Enable the plugin in DMS settings
3. The widget will appear in your status bar

## Usage

### Status Bar

- Click the widget to open the todo list popup
- The icon color changes based on pending items status

### Popup Interface

- **Add Todo**: Type in the input field, select priority, and press Enter or click the Add button
- **Toggle Complete**: Click the circle icon next to any todo
- **Delete**: Hover over a todo and click the X button
- **Scroll**: Use mouse wheel to scroll through long lists

## Data Storage

Todos are automatically persisted to DMS plugin storage. No manual configuration needed.

## Permissions

- `settings_read`: Read saved todo data
- `settings_write`: Save todo data

## License

MIT License - See plugin.json for details.

## Author

Obmutescence

## Feedback & Contributions

Suggestions for improvements and feature requests are always welcome.
If you have ideas, encounter issues, or want to see new features, feel free to open an issue or submit a pull request.
