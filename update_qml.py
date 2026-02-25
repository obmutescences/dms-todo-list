import sys

# Read the original file
with open('TodoWidget.qml', 'r') as f:
    content = f.read()

# We'll just write the entire content that we intend to put.
new_content = """import QtQuick
import QtQuick.Controls
import qs.Common
import qs.Widgets
import qs.Modules.Plugins
import "./components"

PluginComponent {
    id: root

    readonly property string pluginId: "todoPlugin"

    // ── Horizontal bar pill ──────────────────────────────────────────────────
    horizontalBarPill: Component {
        Row {
            spacing: Theme.spacingXS
            anchors.verticalCenter: parent.verticalCenter

            DankIcon {
                name: "check_box"
                size: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale)
                color: TodoService.pendingCount > 0 ? Theme.widgetTextColor : Theme.primary
                anchors.verticalCenter: parent.verticalCenter
            }

            StyledText {
                text: TodoService.pendingCount + " Todo"
                font.pixelSize: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale)
                color: TodoService.pendingCount > 0 ? Theme.widgetTextColor : Theme.primary
                anchors.verticalCenter: parent.verticalCenter
            }
        }
    }

    // ── Vertical bar pill ────────────────────────────────────────────────────
    verticalBarPill: Component {
        Column {
            anchors.horizontalCenter: parent.horizontalCenter
            spacing: 2

            DankIcon {
                name: "check_box"
                size: Theme.barTextSize(root.barThickness, root.barConfig?.fontScale)
                color: TodoService.pendingCount > 0 ? Theme.widgetTextColor : Theme.primary
                anchors.horizontalCenter: parent.horizontalCenter
            }

            StyledText {
                text: TodoService.pendingCount + ""
                font.pixelSize: Math.max(8, Theme.barTextSize(root.barThickness, root.barConfig?.fontScale) - 2)
                color: TodoService.pendingCount > 0 ? Theme.widgetTextColor : Theme.primary
                anchors.horizontalCenter: parent.horizontalCenter
            }
        }
    }

    // ── Popout ───────────────────────────────────────────────────────────────
    popoutContent: Component {
        PopoutComponent {
            id: popoutRoot
            headerText: "Todo List (" + TodoService.pendingCount + " pending)"
            showCloseButton: true

            // Priority palette – accessible from delegate via popoutRoot
            readonly property var pColors: ["#9CCC65", "#FFA000", "#F4511E"]
            readonly property var pLabels: ["Low", "Med", "High"]
            property int newPriority: 1

            function formatTimestamp(ms) {
                const diff = Date.now() - ms
                const m = Math.floor(diff / 60000)
                if (m < 1) return "Just now"
                if (m < 60) return m + "m ago"
                const h = Math.floor(m / 60)
                if (h < 24) return h + "h ago"
                const d = Math.floor(h / 24)
                if (d === 1) return "Yesterday"
                if (d < 7) return d + "d ago"
                
                const date = new Date(ms)
                const pad = n => String(n).padStart(2, "0")
                return date.getFullYear() + "-" + pad(date.getMonth() + 1) + "-" + pad(date.getDate())
            }

            // ── Reusable todo-item delegate ───────────────────────────────────
            Component {
                id: todoItemDelegate

                Item {
                    id: delegateRoot
                    width: parent.width
                    
                    property var todo: modelData
                    property bool isEditing: false
                    property bool confirmDelete: false
                    property bool isDeleting: false

                    height: isDeleting ? 0 : (todo.completed && todo.completedAt ? 68 : 54)
                    opacity: isDeleting ? 0.0 : 1.0
                    clip: isDeleting

                    Behavior on height { NumberAnimation { duration: 250; easing.type: Easing.OutQuart } }
                    Behavior on opacity { NumberAnimation { duration: 200 } }

                    onOpacityChanged: {
                        if (opacity === 0.0 && isDeleting) {
                            TodoService.deleteTodo(todo.id)
                        }
                    }

                    // Hover background / Card (rendered first → below all other children)
                    Rectangle {
                        anchors.fill: parent
                        anchors.leftMargin: Theme.spacingS
                        anchors.rightMargin: Theme.spacingS
                        anchors.topMargin: 2
                        anchors.bottomMargin: 2
                        radius: Theme.cornerRadius
                        color: rowHover.containsMouse
                            ? Theme.withAlpha(Theme.surfaceText, 0.04)
                            : (delegateRoot.todo.completed ? Theme.withAlpha(Theme.surfaceText, 0.02) : "transparent")
                        border.width: 1
                        border.color: rowHover.containsMouse
                            ? Theme.withAlpha(Theme.surfaceText, 0.08)
                            : (isEditing ? popoutRoot.pColors[Math.max(0, Math.min(2, delegateRoot.todo.priority))] : "transparent")
                        Behavior on color { ColorAnimation { duration: 150 } }
                        Behavior on border.color { ColorAnimation { duration: 150 } }

                        // Left priority indicator
                        Rectangle {
                            width: 4
                            height: 16
                            radius: 2
                            anchors.left: parent.left
                            anchors.leftMargin: 8
                            anchors.verticalCenter: parent.verticalCenter
                            color: popoutRoot.pColors[Math.max(0, Math.min(2, delegateRoot.todo.priority))]
                            opacity: delegateRoot.todo.completed ? 0.35 : 1.0
                            Behavior on opacity { NumberAnimation { duration: 150 } }
                        }
                    }

                    // Toggle circle
                    Item {
                        id: toggleArea
                        width: 36
                        height: 36
                        anchors.left: parent.left
                        anchors.leftMargin: Theme.spacingS + 16
                        anchors.verticalCenter: parent.verticalCenter
                        opacity: isEditing ? 0.3 : 1.0
                        enabled: !isEditing

                        Rectangle {
                            anchors.centerIn: parent
                            width: 20
                            height: 20
                            radius: 10
                            color: delegateRoot.todo.completed
                                ? Theme.withAlpha(
                                    popoutRoot.pColors[Math.max(0, Math.min(2, delegateRoot.todo.priority))],
                                    0.15)
                                : "transparent"
                            border.color: delegateRoot.todo.completed
                                ? popoutRoot.pColors[Math.max(0, Math.min(2, delegateRoot.todo.priority))]
                                : Theme.withAlpha(Theme.surfaceText, 0.35)
                            border.width: 1.5

                            scale: toggleMouse.pressed ? 0.8 : 1.0

                            Behavior on color { ColorAnimation { duration: 150 } }
                            Behavior on border.color { ColorAnimation { duration: 150 } }
                            Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutBack } }

                            DankIcon {
                                anchors.centerIn: parent
                                name: "check"
                                size: 11
                                color: popoutRoot.pColors[Math.max(0, Math.min(2, delegateRoot.todo.priority))]
                                opacity: delegateRoot.todo.completed ? 1.0 : 0.0
                                scale: delegateRoot.todo.completed ? 1.0 : 0.5
                                Behavior on opacity { NumberAnimation { duration: 200 } }
                                Behavior on scale { NumberAnimation { duration: 200; easing.type: Easing.OutBack } }
                            }
                        }

                        MouseArea {
                            id: toggleMouse
                            anchors.fill: parent
                            cursorShape: Qt.PointingHandCursor
                            onClicked: TodoService.toggleTodo(delegateRoot.todo.id)
                        }
                    }

                    // Todo text + completion time
                    Column {
                        anchors.left: toggleArea.right
                        anchors.leftMargin: 4
                        anchors.right: deleteArea.left
                        anchors.rightMargin: 4
                        anchors.verticalCenter: parent.verticalCenter
                        spacing: 3

                        Item {
                            width: parent.width
                            height: isEditing ? editInput.implicitHeight + 8 : todoText.implicitHeight

                            Text {
                                id: todoText
                                width: parent.width
                                text: delegateRoot.todo.text
                                font.pixelSize: Theme.fontSizeSmall
                                color: delegateRoot.todo.completed
                                    ? Theme.withAlpha(Theme.surfaceText, 0.35)
                                    : Theme.surfaceText
                                elide: Text.ElideRight
                                visible: !isEditing
                                Behavior on color { ColorAnimation { duration: 150 } }
                                
                                MouseArea {
                                    anchors.fill: parent
                                    cursorShape: Qt.IBeamCursor
                                    onDoubleClicked: {
                                        if (!delegateRoot.todo.completed) {
                                            delegateRoot.isEditing = true
                                            editInput.text = delegateRoot.todo.text
                                            editInput.forceActiveFocus()
                                        }
                                    }
                                }
                            }

                            TextInput {
                                id: editInput
                                width: parent.width
                                anchors.verticalCenter: parent.verticalCenter
                                font.pixelSize: Theme.fontSizeSmall
                                color: Theme.surfaceText
                                visible: isEditing
                                selectByMouse: true
                                selectionColor: Theme.withAlpha(Theme.primary, 0.3)
                                
                                onEditingFinished: {
                                    if (delegateRoot.isEditing) {
                                        TodoService.editTodo(delegateRoot.todo.id, text)
                                        delegateRoot.isEditing = false
                                    }
                                }
                                onActiveFocusChanged: {
                                    if (!activeFocus && delegateRoot.isEditing) {
                                        delegateRoot.isEditing = false
                                    }
                                }
                            }

                            // Animated strikethrough
                            Rectangle {
                                height: 1.5
                                radius: 0.5
                                color: Theme.withAlpha(Theme.surfaceText, 0.35)
                                anchors.verticalCenter: parent.verticalCenter
                                anchors.left: parent.left
                                width: delegateRoot.todo.completed ? Math.min(todoText.contentWidth, todoText.width) : 0
                                Behavior on width { NumberAnimation { duration: 250; easing.type: Easing.OutQuart } }
                                opacity: delegateRoot.todo.completed ? 1.0 : 0.0
                                Behavior on opacity { NumberAnimation { duration: 200 } }
                                visible: !isEditing
                            }
                        }

                        Text {
                            width: parent.width
                            visible: delegateRoot.todo.completed && !!delegateRoot.todo.completedAt && !isEditing
                            text: delegateRoot.todo.completedAt
                                ? popoutRoot.formatTimestamp(delegateRoot.todo.completedAt) : ""
                            font.pixelSize: Theme.fontSizeSmall - 2
                            color: Theme.withAlpha(Theme.surfaceText, 0.3)
                        }
                    }

                    // Delete button
                    Item {
                        id: deleteArea
                        width: confirmDelete ? 72 : 36
                        height: 36
                        anchors.right: parent.right
                        anchors.rightMargin: Theme.spacingS + 4
                        anchors.verticalCenter: parent.verticalCenter
                        clip: true
                        Behavior on width { NumberAnimation { duration: 200; easing.type: Easing.OutQuart } }

                        Timer {
                            id: confirmTimer
                            interval: 3000
                            onTriggered: confirmDelete = false
                        }

                        // Normal delete icon
                        Item {
                            width: 36
                            height: 36
                            anchors.right: parent.right
                            opacity: confirmDelete ? 0.0 : 1.0
                            visible: opacity > 0
                            Behavior on opacity { NumberAnimation { duration: 150 } }
                            
                            Rectangle {
                                anchors.centerIn: parent
                                width: 28
                                height: 28
                                radius: 14
                                color: delHover.containsMouse ? Theme.error : "transparent"
                                opacity: delHover.containsMouse ? 0.15 : 0.0
                                Behavior on opacity { NumberAnimation { duration: 150 } }
                            }

                            DankIcon {
                                anchors.centerIn: parent
                                name: "close"
                                size: 14
                                color: delHover.containsMouse
                                    ? Theme.error
                                    : Theme.withAlpha(Theme.surfaceText, 0.25)
                                Behavior on color { ColorAnimation { duration: 150 } }
                            }

                            MouseArea {
                                id: delHover
                                anchors.fill: parent
                                hoverEnabled: true
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    delegateRoot.confirmDelete = true
                                    confirmTimer.start()
                                }
                            }
                        }

                        // Confirm delete button
                        Rectangle {
                            width: 72
                            height: 28
                            radius: 14
                            anchors.right: parent.right
                            anchors.verticalCenter: parent.verticalCenter
                            color: Theme.error
                            opacity: confirmDelete ? 1.0 : 0.0
                            visible: opacity > 0
                            Behavior on opacity { NumberAnimation { duration: 200 } }

                            Text {
                                anchors.centerIn: parent
                                text: "Delete"
                                font.pixelSize: Theme.fontSizeSmall - 2
                                color: "white"
                                font.weight: Font.Medium
                            }

                            MouseArea {
                                anchors.fill: parent
                                cursorShape: Qt.PointingHandCursor
                                onClicked: {
                                    delegateRoot.isDeleting = true
                                }
                            }
                        }
                    }

                    // Full-row hover detector
                    MouseArea {
                        id: rowHover
                        anchors.fill: parent
                        hoverEnabled: true
                        acceptedButtons: Qt.NoButton
                        propagateComposedEvents: true
                    }
                }
            }

            // ── Main layout ───────────────────────────────────────────────────
            Column {
                width: parent.width
                spacing: 0

                // ── Scrollable list area ──────────────────────────────────────
                Item {
                    id: listArea
                    width: parent.width
                    height: Math.min(listCol.height, 400)

                    Flickable {
                        id: flick
                        anchors.fill: parent
                        contentHeight: listCol.height
                        clip: true
                        boundsMovement: Flickable.StopAtBounds

                        ScrollBar.vertical: ScrollBar {
                            id: vbar
                            active: true
                            width: 6
                            policy: ScrollBar.AsNeeded
                            contentItem: Rectangle {
                                implicitWidth: 6
                                radius: 3
                                color: vbar.pressed ? Theme.withAlpha(Theme.surfaceText, 0.4) : Theme.withAlpha(Theme.surfaceText, 0.2)
                            }
                        }

                        Column {
                            id: listCol
                            width: flick.width
                            spacing: 0

                            add: Transition {
                                NumberAnimation { properties: "opacity"; from: 0; to: 1; duration: 250 }
                                NumberAnimation { properties: "y"; from: -10; duration: 250; easing.type: Easing.OutQuad }
                            }
                            move: Transition {
                                NumberAnimation { properties: "y"; duration: 250; easing.type: Easing.OutQuart }
                            }

                            // ── Empty state ───────────────────────────────────
                            Item {
                                width: parent.width
                                height: (TodoService.pendingTodos.length + TodoService.completedTodos.length) === 0
                                    ? 140 : 0
                                visible: height > 0
                                opacity: visible ? 1.0 : 0.0
                                Behavior on opacity { NumberAnimation { duration: 300 } }

                                Column {
                                    anchors.centerIn: parent
                                    spacing: Theme.spacingS

                                    Item {
                                        width: 48
                                        height: 48
                                        anchors.horizontalCenter: parent.horizontalCenter

                                        DankIcon {
                                            id: emptyIcon
                                            name: "check_circle"
                                            size: 48
                                            color: Theme.withAlpha(Theme.primary, 0.3)
                                            anchors.centerIn: parent

                                            transform: Translate { id: floatAnim; y: 0 }
                                            SequentialAnimation {
                                                running: emptyIcon.visible
                                                loops: Animation.Infinite
                                                NumberAnimation { target: floatAnim; property: "y"; to: -6; duration: 1500; easing.type: Easing.InOutSine }
                                                NumberAnimation { target: floatAnim; property: "y"; to: 0; duration: 1500; easing.type: Easing.InOutSine }
                                            }
                                        }
                                    }

                                    StyledText {
                                        text: "All caught up!"
                                        font.pixelSize: Theme.fontSizeMedium
                                        font.weight: Font.DemiBold
                                        color: Theme.withAlpha(Theme.surfaceText, 0.6)
                                        anchors.horizontalCenter: parent.horizontalCenter
                                    }
                                    
                                    StyledText {
                                        text: "Take a break or add a new task."
                                        font.pixelSize: Theme.fontSizeSmall
                                        color: Theme.withAlpha(Theme.surfaceText, 0.4)
                                        anchors.horizontalCenter: parent.horizontalCenter
                                    }
                                }
                            }

                            // ── Pending section header ────────────────────────
                            Item {
                                width: parent.width
                                height: TodoService.pendingTodos.length > 0 ? 32 : 0
                                visible: height > 0

                                StyledText {
                                    anchors.left: parent.left
                                    anchors.leftMargin: Theme.spacingM
                                    anchors.verticalCenter: parent.verticalCenter
                                    text: "Pending  " + TodoService.pendingTodos.length
                                    font.pixelSize: Theme.fontSizeSmall
                                    color: Theme.withAlpha(Theme.surfaceText, 0.5)
                                    font.weight: Font.Medium
                                }
                            }

                            // ── Pending items ─────────────────────────────────
                            Repeater {
                                model: TodoService.pendingTodos
                                delegate: todoItemDelegate
                            }

                            // ── Completed section header ──────────────────────
                            Item {
                                width: parent.width
                                height: TodoService.completedTodos.length > 0 ? 40 : 0
                                visible: height > 0

                                Rectangle {
                                    width: parent.width - Theme.spacingM * 2
                                    height: 1
                                    anchors.horizontalCenter: parent.horizontalCenter
                                    anchors.top: parent.top
                                    anchors.topMargin: 10
                                    color: Theme.withAlpha(Theme.surfaceText, 0.1)
                                }

                                StyledText {
                                    anchors.left: parent.left
                                    anchors.leftMargin: Theme.spacingM
                                    anchors.bottom: parent.bottom
                                    anchors.bottomMargin: 4
                                    text: "Completed  " + TodoService.completedTodos.length
                                    font.pixelSize: Theme.fontSizeSmall
                                    color: Theme.withAlpha(Theme.surfaceText, 0.5)
                                    font.weight: Font.Medium
                                }

                                // Clear All button
                                StyledText {
                                    anchors.right: parent.right
                                    anchors.rightMargin: Theme.spacingM
                                    anchors.bottom: parent.bottom
                                    anchors.bottomMargin: 4
                                    text: "Clear All"
                                    font.pixelSize: Theme.fontSizeSmall - 1
                                    color: clearHover.containsMouse ? Theme.error : Theme.withAlpha(Theme.surfaceText, 0.4)
                                    font.weight: Font.Medium
                                    Behavior on color { ColorAnimation { duration: 150 } }
                                    
                                    MouseArea {
                                        id: clearHover
                                        anchors.fill: parent
                                        hoverEnabled: true
                                        cursorShape: Qt.PointingHandCursor
                                        onClicked: TodoService.clearCompleted()
                                    }
                                }
                            }

                            // ── Completed items ───────────────────────────────
                            Repeater {
                                model: TodoService.completedTodos
                                delegate: todoItemDelegate
                            }

                            // Bottom padding
                            Item { width: 1; height: Theme.spacingS }
                        }
                    }

                    // Wheel handler – sits on top of Flickable, intercepts scroll
                    MouseArea {
                        anchors.fill: parent
                        acceptedButtons: Qt.NoButton
                        onWheel: wheel => {
                            const max = Math.max(0, flick.contentHeight - flick.height)
                            flick.contentY = Math.max(0, Math.min(max,
                                flick.contentY - wheel.angleDelta.y * 0.5))
                            wheel.accepted = true
                        }
                    }
                }

                // ── Separator ─────────────────────────────────────────────────
                Rectangle {
                    width: parent.width
                    height: 1
                    color: Theme.withAlpha(Theme.surfaceText, 0.1)
                }

                // ── Add-new-todo section ──────────────────────────────────────
                Item {
                    width: parent.width
                    height: addCol.implicitHeight + Theme.spacingM * 2

                    Column {
                        id: addCol
                        width: parent.width - Theme.spacingM * 2
                        anchors.centerIn: parent
                        spacing: Theme.spacingS

                        // Priority selector
                        Rectangle {
                            width: parent.width
                            height: 32
                            radius: Theme.cornerRadius
                            color: Theme.withAlpha(Theme.surfaceText, 0.04)
                            border.width: 1
                            border.color: Theme.withAlpha(Theme.surfaceText, 0.08)

                            // Animated indicator
                            Rectangle {
                                id: priIndicator
                                width: parent.width / 3
                                height: parent.height
                                radius: Theme.cornerRadius
                                color: popoutRoot.pColors[popoutRoot.newPriority]
                                x: popoutRoot.newPriority * width

                                Behavior on x { NumberAnimation { duration: 250; easing.type: Easing.OutQuart } }
                                Behavior on color { ColorAnimation { duration: 250 } }
                                
                                border.width: 1
                                border.color: Theme.withAlpha("black", 0.1)
                            }

                            Row {
                                anchors.fill: parent
                                
                                Repeater {
                                    model: popoutRoot.pLabels
                                    delegate: Item {
                                        width: parent.width / 3
                                        height: parent.height
                                        
                                        Item {
                                            anchors.centerIn: parent
                                            width: parent.width
                                            height: parent.height
                                            scale: priMouse.pressed ? 0.85 : 1.0
                                            Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutBack } }

                                            Text {
                                                anchors.centerIn: parent
                                                text: modelData
                                                font.pixelSize: Theme.fontSizeSmall - 1
                                                font.weight: popoutRoot.newPriority === index ? Font.Bold : Font.Medium
                                                color: popoutRoot.newPriority === index
                                                    ? "white"
                                                    : Theme.withAlpha(Theme.surfaceText, 0.6)
                                                Behavior on color { ColorAnimation { duration: 200 } }
                                            }
                                        }

                                        MouseArea {
                                            id: priMouse
                                            anchors.fill: parent
                                            cursorShape: Qt.PointingHandCursor
                                            onClicked: popoutRoot.newPriority = index
                                        }
                                    }
                                }
                            }
                        }

                        // Text input + add button
                        Row {
                            width: parent.width
                            spacing: Theme.spacingS

                            // Input field
                            Rectangle {
                                id: inputBg
                                width: parent.width - addBtn.width - Theme.spacingS
                                height: 38
                                radius: Theme.cornerRadius
                                color: todoInput.activeFocus ? Theme.withAlpha(Theme.surfaceText, 0.02) : Theme.withAlpha(Theme.surfaceText, 0.05)
                                border.width: 1.5
                                border.color: todoInput.activeFocus
                                    ? popoutRoot.pColors[popoutRoot.newPriority]
                                    : Theme.withAlpha(Theme.surfaceText, 0.1)
                                Behavior on border.color { ColorAnimation { duration: 200 } }
                                Behavior on color { ColorAnimation { duration: 200 } }

                                // Placeholder
                                StyledText {
                                    anchors.fill: parent
                                    anchors.leftMargin: Theme.spacingM
                                    verticalAlignment: Text.AlignVCenter
                                    text: "What needs to be done?"
                                    font.pixelSize: Theme.fontSizeSmall
                                    color: Theme.withAlpha(Theme.surfaceText, 0.35)
                                    visible: !todoInput.text && !todoInput.activeFocus
                                }

                                TextInput {
                                    id: todoInput
                                    anchors.fill: parent
                                    anchors.leftMargin: Theme.spacingM
                                    anchors.rightMargin: Theme.spacingM
                                    verticalAlignment: TextInput.AlignVCenter
                                    color: Theme.surfaceText
                                    font.pixelSize: Theme.fontSizeSmall
                                    clip: true
                                    selectByMouse: true

                                    Keys.onReturnPressed: {
                                        const t = text.trim()
                                        if (t.length > 0) {
                                            TodoService.addTodo(t, popoutRoot.newPriority)
                                            text = ""
                                        }
                                    }
                                }
                            }

                            // Add button
                            Rectangle {
                                id: addBtn
                                width: 44
                                height: 38
                                radius: Theme.cornerRadius
                                color: popoutRoot.pColors[popoutRoot.newPriority]
                                opacity: addBtnHover.containsMouse ? 1.0 : 0.85
                                scale: addBtnHover.pressed ? 0.92 : 1.0
                                Behavior on opacity { NumberAnimation { duration: 150 } }
                                Behavior on scale { NumberAnimation { duration: 150; easing.type: Easing.OutBack } }
                                Behavior on color { ColorAnimation { duration: 250 } }

                                DankIcon {
                                    anchors.centerIn: parent
                                    name: "add"
                                    size: 20
                                    color: "white"
                                    rotation: addBtnHover.containsMouse ? 90 : 0
                                    Behavior on rotation { NumberAnimation { duration: 250; easing.type: Easing.OutBack } }
                                }

                                MouseArea {
                                    id: addBtnHover
                                    anchors.fill: parent
                                    hoverEnabled: true
                                    cursorShape: Qt.PointingHandCursor
                                    onClicked: {
                                        const t = todoInput.text.trim()
                                        if (t.length > 0) {
                                            TodoService.addTodo(t, popoutRoot.newPriority)
                                            todoInput.text = ""
                                        }
                                    }
                                }
                            }
                        }
                    }
                }
            }
        }
    }
}
"""

with open('TodoWidget.qml', 'w') as f:
    f.write(new_content)
