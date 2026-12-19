# Installation

## Requirements

- Python 3.11 or newer, subject to dependency support
- Git for source installation
- A compatible operating system

## Clone the Repository

Clone the authorized MedRegEval repository using Git.

## Create a Virtual Environment

Windows:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Linux and macOS:

```bash
python3.11 -m venv .venv
source .venv/bin/activate
```

## Core Installation

```bash
python -m pip install -e .
```

## Full Research Installation

```bash
python -m pip install -e ".[viz3d,reporting]"
```

## Developer Installation

```bash
python -m pip install -e ".[dev,viz3d,reporting,docs]"
```

## Verify Installation

```bash
medregeval doctor
medregeval version
medregeval --help
```

Optional 3D rendering may require additional system
graphics libraries in headless environments.