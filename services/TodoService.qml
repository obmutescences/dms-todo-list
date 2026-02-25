pragma Singleton
pragma ComponentBehavior: Bound

import QtQuick
import qs.Services

QtObject {
    id: root

    readonly property string pluginId: "todoPlugin"

    // Raw list – always replaced (never mutated) so bindings react
    property var todos: []

    // Derived sorted lists – updated explicitly after every mutation
    property var pendingTodos: []
    property var completedTodos: []
    property int pendingCount: 0

    // ── Persistence ──────────────────────────────────────────────────────────

    function loadTodos() {
        const raw = PluginService.loadPluginData(pluginId, "todos")
        if (raw) {
            try {
                const parsed = JSON.parse(raw)
                if (Array.isArray(parsed)) {
                    todos = parsed
                }
            } catch (e) {
                console.warn("TodoService: failed to parse saved todos:", e)
                todos = []
            }
        }
        _updateDerived()
    }

    function saveTodos() {
        PluginService.savePluginData(pluginId, "todos", JSON.stringify(todos))
    }

    // ── Internal helpers ─────────────────────────────────────────────────────

    function _updateDerived() {
        const pending = []
        const done = []
        for (let i = 0; i < todos.length; i++) {
            if (todos[i].completed) {
                done.push(todos[i])
            } else {
                pending.push(todos[i])
            }
        }
        // Pending: highest priority first, then oldest first
        pending.sort((a, b) => {
            if (b.priority !== a.priority) return b.priority - a.priority
            return a.createdAt - b.createdAt
        })
        // Completed: newest first
        done.sort((a, b) => b.createdAt - a.createdAt)

        pendingTodos = pending
        completedTodos = done
        pendingCount = pending.length
    }

    // ── Public API ───────────────────────────────────────────────────────────

    // priority: 0 = low (green), 1 = medium (orange), 2 = high (red)
    function addTodo(text, priority) {
        if (!text || text.trim().length === 0) return
        const id = Date.now().toString(36) + Math.random().toString(36).substring(2, 7)
        const newList = todos.slice()
        newList.push({
            id: id,
            text: text.trim(),
            priority: priority,
            completed: false,
            createdAt: Date.now()
        })
        todos = newList
        saveTodos()
        _updateDerived()
    }

    function deleteTodo(id) {
        todos = todos.filter(t => t.id !== id)
        saveTodos()
        _updateDerived()
    }

    function editTodo(id, newText) {
        if (!newText || newText.trim().length === 0) return
        todos = todos.map(t => {
            if (t.id !== id) return t
            return {
                id: t.id,
                text: newText.trim(),
                priority: t.priority,
                completed: t.completed,
                createdAt: t.createdAt,
                completedAt: t.completedAt
            }
        })
        saveTodos()
        _updateDerived()
    }

    function clearCompleted() {
        todos = todos.filter(t => !t.completed)
        saveTodos()
        _updateDerived()
    }

    function toggleTodo(id) {
        todos = todos.map(t => {
            if (t.id !== id) return t
            const completing = !t.completed
            return {
                id: t.id,
                text: t.text,
                priority: t.priority,
                completed: completing,
                createdAt: t.createdAt,
                completedAt: completing ? Date.now() : 0
            }
        })
        saveTodos()
        _updateDerived()
    }

    Component.onCompleted: {
        loadTodos()
    }
}
