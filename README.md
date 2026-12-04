# TaskFlow — To-Do List Manager

A desktop task manager built with Python, Tkinter/ttk and SQLite.

## Features
- Add, view, edit and delete tasks (full CRUD)
- Priority levels: High, Medium and Low
- Deadline date and reminder popup for tasks due today or overdue
- Completed-task tracking and task reopening
- Search by title or description
- Filter by status and priority
- Dashboard counts for total, active and completed tasks
- SQLite persistence: tasks remain after restarting the app
- CSV export
- Resizable window, menu bar, keyboard shortcuts and confirmation dialogs
- Input validation with clear messages

## Requirements
- Python 3.10 or newer
- Tkinter (included with most standard Windows Python installations)
- No third-party packages

## Run on Windows
1. Extract the ZIP file.
2. Open the extracted `TaskFlow_ToDo_Manager` folder.
3. Click the folder address bar, type `cmd`, and press Enter.
4. In the Command Prompt, run:

   ```bash
   python main.py
   ```

If `python` is not recognized, try `py main.py`.

## Keyboard shortcuts
- `Ctrl + N`: Add task
- `Ctrl + E`: Edit selected task
- `Ctrl + F`: Focus search
- `Delete`: Delete selected task

## Tests
Run:

```bash
python -m unittest discover -s tests -v
```

## Data storage
The application creates `taskflow.db` in the project folder automatically. Keep this file to preserve your tasks. Do not delete it unless you want to reset the task list.

## Project structure
```text
TaskFlow_ToDo_Manager/
├── main.py
├── taskflow/
│   ├── __init__.py
│   ├── app.py
│   └── database.py
├── tests/
│   └── test_database.py
├── docs/
│   ├── wireframes/
│   └── usability-testing/
└── README.md
```

## Important submission note
Before submitting for a course, run the app on your own computer, test every feature, take genuine screenshots, and conduct usability testing with at least three real participants. Record their actual task success, completion times and problems. Do not invent test results. Add real before/after screenshots for at least three fixes if required by the assignment.
