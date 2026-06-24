Tora Trajectory Studio — README

Introduction
------------
Tora Trajectory Studio is a desktop application (PySide6) that provides a graphical interface to draw 2D trajectories and trigger remote text-to-video (T2V) generation using the Tora project on a GPU machine reachable via SSH (ProxyJump / bastion).

Features
--------
- Draw trajectories in freehand mode (mouse) or choose predefined shapes (circle, square, triangle, line).
- Automatic trajectory resampling (configurable number of points).
- Export / copy trajectory as plain text (one line per point: x,y).
- Remote video generation via SSH + SFTP: send prompt and trajectory, run Tora on the GPU, retrieve the produced video.
- Real-time generation tracking inside the UI (status messages and progress bar).

Prerequisites
-------------
- Python 3.9+ installed.
- Local SSH private key available at `~/.ssh/id_rsa`.
- SSH config file (`~/.ssh/config`) set up to allow ProxyJump from the bastion to the GPU machine.

Minimal example for `~/.ssh/config` (adapt to your environment):

Host ssh.enst.fr
    HostName ssh.enst.fr
    User dubus-25
    IdentityFile ~/.ssh/id_rsa
    ForwardAgent yes

Host 137.194.176.64
    HostName 137.194.176.64
    User artishow_2026
    IdentityFile ~/.ssh/id_rsa
    ProxyJump dubus-25@ssh.enst.fr

Installation
------------
Only four files will be committed to Git for the minimal distribution:

- `ssh_config_example` — example SSH config to copy into `~/.ssh/config`.
- `tora_gui.py` — the GUI application.
- `tora_ssh.py` — SSH/SFTP and remote orchestration module.
- `README_ULTIME.md` — this document.

Create and activate a virtual environment (PowerShell):

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install the required packages into your virtual environment as needed :

```powershell
pip install PySide6==6.7.0 Paramiko==3.4.0
```

Ensure `~/.ssh/id_rsa` and `~/.ssh/config` are present and correct.

Running the application
-----------------------
Start the GUI after activating the environment:

```powershell
python tora_gui.py
```

Project structure
-----------------
The repository will contain exactly these four files:

- `ssh_config_example`
- `tora_gui.py`
- `tora_ssh.py`
- `README_ULTIME.md`

Detailed usage
--------------
1. Launch `tora_gui.py`.
2. In the left column enter a textual prompt describing the video.
3. Draw on the canvas (free mode) or select a shape; adjust size and position.
4. Adjust the number of resampled points (slider / spinbox).
5. Copy or export the trajectory using the available buttons.
6. Click `Generate video`: the app will create a temporary trajectory file and call `generate_video_async()` which:

- establishes an SSH connection using `ToraSSHManager`;
- uploads the trajectory and prompt to the remote host via SFTP;
- runs the Tora generation command remotely in background;
- polls for the output file and downloads it when ready;
- removes remote temporary files and reports status to the UI.

Implementation summary
----------------------
- `tora_gui.py`: builds the PySide6 UI, handles user inputs (prompt, drawing, shape selection, point count), previews/export functions, and invokes `generate_video_async()` with callbacks for status, errors and completion. The UI disables controls during generation and displays progress/status updates.
- `tora_ssh.py`: provides `ToraSSHManager` which wraps connection setup (ProxyJump via bastion), SFTP upload of `trajectory.txt` and `prompt.txt`, remote command launch (sourcing `conda.sh` and running the Tora inference script under `nohup`), polling for the generated file and downloading it, plus remote cleanup. `generate_video_async()` runs the orchestration in a background thread and marshals UI callbacks to the Qt main thread.
