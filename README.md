# Expense Tracker

## Description

A modular command-line Python application designed to help users efficiently record, manage, and track their daily expenses. It features a persistent JSON-based storage system, input validation, and expense summaries to keep your finances organized.

## Features

- **Expense Recording:** Easily add new expenses by providing a description, category, and monetary amount.
- **Persistent Storage:** Automatically saves and loads expense data using a JSON file, preserving records between application sessions.
- **Expense Summary:** View recorded expenses, the total amount spent, and the number of recorded expenses.
- **Interactive Menu:** Navigate through application options using a simple, terminal-driven command-line interface.
- **Input Validation:** Handles invalid menu choices and displays an error message without terminating the application.
- **Graceful Exit:** Exit the application cleanly while keeping saved expense records.

## Technologies Used

- **Python:** Core programming language used for the application logic and modular architecture (`main.py`, `expenses.py`, `reports.py`, `storage.py`).
- **JSON:** Lightweight data-interchange format used for persistent storage (`expenses.json`).
- **Command-Line Interface (CLI):** Terminal-based interface that allows users to interact with the application through a menu.

## Project Structure
projects/
│
├── expense_tracker/
│   ├── __init__.py
│   ├── main.py
│   ├── expenses.py
│   ├── reports.py
│   └── storage.py
│
├── expenses.json
├── test_main.py
├── test_storage_manual.py
└── README.md
## Installation and Usage

### 1. Clone the repository

### 2. Navigate to the project directory

'''powershell
cd projects

### 3. Create a virtual environment

python -m venv .venv

### 4. Activate the virtual environment

.\.venv\Scripts\Activate.ps1

### 5. Run the application

python -m expense_tracker.main

This project is my first step toward becoming a software developer.
