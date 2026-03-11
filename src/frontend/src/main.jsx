import React, { useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import "./styles.css";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function flatten(tasks) {
  return tasks.flatMap((t) => [t, ...flatten(t.children || [])]);
}

function Node({ task, refresh }) {
  const [showEdit, setShowEdit] = useState(false);
  const [title, setTitle] = useState(task.title);
  const [description, setDescription] = useState(task.description || "");
  const [showChild, setShowChild] = useState(false);
  const [childTitle, setChildTitle] = useState("");
  const [childDescription, setChildDescription] = useState("");
  const [error, setError] = useState("");

  async function patch(payload) {
    const res = await fetch(`${API}/tasks/${task.id}`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setError(data.detail || "Failed to update task.");
      return;
    }
    setError("");
    await refresh();
  }

  async function remove() {
    const res = await fetch(`${API}/tasks/${task.id}`, { method: "DELETE" });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setError(data.detail || "Failed to delete task.");
      return;
    }
    await refresh();
  }

  async function addChild(e) {
    e.preventDefault();
    await fetch(`${API}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        title: childTitle,
        description: childDescription,
        parent_id: task.id,
      }),
    });
    setChildTitle("");
    setChildDescription("");
    setShowChild(false);
    await refresh();
  }

  return (
    <li className={`card depth-${task.depth}`}>
      <div className="row">
        <label>
          <input
            type="checkbox"
            checked={task.completed}
            onChange={() => patch({ completed: !task.completed })}
          />
          <span>{task.completed ? "Done" : "Pending"}</span>
        </label>
        <small>Level {task.depth}</small>
      </div>

      {error ? <p className="error">{error}</p> : null}

      {showEdit ? (
        <form
          onSubmit={async (e) => {
            e.preventDefault();
            await patch({ title, description });
            setShowEdit(false);
          }}
          className="stack"
        >
          <input value={title} onChange={(e) => setTitle(e.target.value)} required maxLength={120} />
          <textarea value={description} onChange={(e) => setDescription(e.target.value)} />
          <div className="row">
            <button type="submit">Save</button>
            <button type="button" className="ghost" onClick={() => setShowEdit(false)}>Cancel</button>
          </div>
        </form>
      ) : (
        <>
          <h3>{task.title}</h3>
          <p>{task.description || "No description"}</p>
          <div className="row actions">
            <button type="button" onClick={() => setShowEdit(true)}>Edit</button>
            <button type="button" className="danger" onClick={remove}>Delete</button>
            {task.depth < 2 ? (
              <button type="button" className="ghost" onClick={() => setShowChild(!showChild)}>Add subtask</button>
            ) : null}
          </div>
        </>
      )}

      {showChild ? (
        <form onSubmit={addChild} className="stack child">
          <input
            value={childTitle}
            onChange={(e) => setChildTitle(e.target.value)}
            placeholder="Subtask title"
            required
            maxLength={120}
          />
          <textarea
            value={childDescription}
            onChange={(e) => setChildDescription(e.target.value)}
            placeholder="Subtask description"
          />
          <div className="row">
            <button type="submit">Create</button>
            <button type="button" className="ghost" onClick={() => setShowChild(false)}>Close</button>
          </div>
        </form>
      ) : null}

      {task.children?.length ? (
        <ul className="children">
          {task.children.map((child) => (
            <Node key={child.id} task={child} refresh={refresh} />
          ))}
        </ul>
      ) : null}
    </li>
  );
}

function App() {
  const [tasks, setTasks] = useState([]);
  const [title, setTitle] = useState("");
  const [description, setDescription] = useState("");
  const [parentId, setParentId] = useState("");
  const [error, setError] = useState("");

  async function refresh() {
    try {
      const res = await fetch(`${API}/tasks`);
      const data = await res.json();
      setTasks(data);
      setError("");
    } catch (e) {
      setError("Could not connect to API.");
    }
  }

  useEffect(() => {
    refresh();
  }, []);

  const parentOptions = useMemo(() => flatten(tasks).filter((task) => task.depth < 2), [tasks]);

  async function createTask(e) {
    e.preventDefault();
    const payload = { title, description };
    if (parentId) payload.parent_id = Number(parentId);

    const res = await fetch(`${API}/tasks`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      setError(data.detail || "Failed to create task.");
      return;
    }

    setTitle("");
    setDescription("");
    setParentId("");
    await refresh();
  }

  return (
    <div className="shell">
      <header>
        <h1>MicroTaskManager V8</h1>
        <p>Section 4 remediation cycle: complete hierarchical checklist UI.</p>
      </header>

      <main className="grid">
        <section className="panel">
          <h2>Create task</h2>
          <form onSubmit={createTask} className="stack">
            <input
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Task title"
              required
              maxLength={120}
            />
            <textarea
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              placeholder="Description"
            />
            <select value={parentId} onChange={(e) => setParentId(e.target.value)}>
              <option value="">Create as root task</option>
              {parentOptions.map((p) => (
                <option key={p.id} value={p.id}>{"-".repeat(p.depth)} {p.title}</option>
              ))}
            </select>
            <button type="submit">Add task</button>
          </form>
        </section>

        <section className="panel">
          <div className="row"><h2>Checklist</h2><button className="ghost" onClick={refresh}>Refresh</button></div>
          {error ? <p className="error">{error}</p> : null}
          {tasks.length === 0 ? <p>No tasks yet.</p> : null}
          <ul className="list">
            {tasks.map((task) => (
              <Node key={task.id} task={task} refresh={refresh} />
            ))}
          </ul>
        </section>
      </main>
    </div>
  );
}

createRoot(document.getElementById("root")).render(<App />);