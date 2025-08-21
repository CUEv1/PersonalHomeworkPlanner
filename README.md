# Personal Homework Planner

A simple command-line homework planner that lets you track assignments from the terminal. Tasks are stored locally in a JSON file so they persist between runs.

## Usage

```bash
python planner.py --help
```

### Add a task
```bash
python planner.py add --subject Math --description "Chapter 2 exercises" --due 2024-09-01
```

### List tasks
```bash
python planner.py list
```

### Mark a task as completed
```bash
python planner.py complete 1
```

### Delete a task
```bash
python planner.py delete 1
```

If you run the script without arguments, an interactive menu will guide you through these actions.

## Data Storage

Tasks are saved in `data/tasks.json`. This file is ignored by git so your personal homework list stays local.
