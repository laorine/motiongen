# Improving Multi-Object Realism in Video Diffusion Models

This repository contains the First-Year, Second-Semester group project developed by a team of 4 students at **Télécom Paris** : **Laorine Lagarde**, **Nadir Mohamed**, **Salim Douida**, **Maximilien Dubus**, supervised by **Kaouther Messaoud**.

## Project Overview

The objective of this project was to extend the capabilities of **Tora**, a trajectory-oriented video generation framework, to handle **multi-object scenarios with independent trajectories**. While the base Tora framework demonstrates high motion fidelity for single-object trajectory control, it struggles significantly when managing scenarios where multiple objects follow distinct paths simultaneously.

> **Project Status:** This exploratory work concluded without a general performance improvement over the base model, but later experiments show that the proposed method outperform the base model on specific cases. This repository primarily documents our implementation attempts, the constraints encountered, and our analytical findings on why the proposed modifications worked or failed at inference time.

---

## Theoretical Background & References

Our work builds directly upon the official Tora framework:
* **Tora Research Paper:** [Tora: Trajectory-oriented Diffusion Transformer for Video Generation (CVPR 2025)](https://arxiv.org/abs/2407.21705)
* **Base Repository:** [Official Alibaba Tora GitHub](https://github.com/alibaba/Tora)

Tora relies on two primary components to steer Diffusion Transformers (DiT):
1.  **Trajectory Extractor (TE):** Encodes trajectory paths into motion patches inhabiting the same latent space as the video patches.
2.  **Motion-Guidance Fuser (MGF):** Integrates these motion patches directly into DiT blocks via adaptive normalization layers to generate trajectory-aligned videos.

---

## Technical Difficulties & Constraints

Several infrastructure and resource limitations impacted our scope of execution during the semester:
* **Virtual Machine Constraints:** Managing restricted storage environments when handling and downloading massive pretrained model weights.
* **Environment Hurdles:** Resolving deep dependency package conflicts while setting up the precise Conda environment required for the official Tora codebase.
* **Strict VRAM Limitations:** Due to strict hardware constraints on our virtual machines, **retraining or fine-tuning the base model to understand multiple trajectories was impossible**.

---

## Explored Methodology

To tackle the multi-object issue without retraining, we explored three main paths:

### 1. Prompt Engineering
We tested explicit object descriptions inside the text prompts to try and guide semantic separation. This resulted in **no consistent improvement** in separating multi-trajectory behaviors.

### 2. Trajectory Smoothing
We varied the Gaussian kernel size applied during the trajectory step to smooth out motion paths. This yielded **no significant effect** on the overall object separation.

### 3. Spatially Routed MGF (`tora_new_formula.pdf`)
This was the core custom technical implementation suggested by Ms.Messaoud:
![New Method Diagram](NewMethodDiag.png)
* **Concept:** Instead of passing a combined trajectory through a single pipeline, we implemented **separate trajectory encoders** for individual object trajectories ($T_1$ and $T_2$).
* **Spatial Masking:** It introduced trajectory-specific modulation matrices combined with spatial masks ($M_1, M_2$) designed to explicitly flag which latent regions corresponded to each specific object.
* **Routing & normalization:** The object's modulation parameters are combined by **symmetric spatial routing**: $\Delta\gamma = \sum_n M_n \odot \Delta\gamma_n$ and $\Delta\beta = \sum_n M_n \odot \Delta\beta_n$. So every object is treated equally and regions outside all masks receive no motion. The masks are normalized by being divided by $\sum_n M_n + \varepsilon$), which rescales any masked pixel to full strength and proved the most reliable for moving both objects.
* **Initial outcome:** In its first form this method reduced overall object consistency and introduced spatial ambiguity, failing to separate the paths cleanly. Later modifications improved this.
You can find more details in the file **`tora_new_formula.pdf`**

### Why It Didn't Work 
The base Tora model was trained without being able to isolate or separate two simultaneous trajectories. By injecting multiple spatially isolated trajectories abruptly during inference (without fine-tuning), the latent representations were pushed completely **Out-of-Distribution (OOD)**. This sudden shift confuses the model's global self-attention mechanism, causing it to compensate by cross-attending to the isolated features and merging independent objects into a single trajectory stream.

### Findings & Refinements

Further experiments refined this picture and showed the method is not always a downgrade: it works under specific conditions:

* **The failure is essentialy a background problem.** Because the base model was never trained on motion restrained to masks, any motion it cannot easily attach to an object leaks into the background. A trajectory that is "too simple" is especially subject to this: the model considers it as background motion, probably a common occurence in the training data, and assigns it to the background instead of an object.
* **A trajectory-complexity "sweet spot".** In the other hand, a trajectory that is "too complex" cannot be bound to a single coherent object. Reliable trajectories requires a path complex enough not to be assigned to the background, but simple enough to remain binded to one object.
* **The method can beat the base model.** With trajectories chosen in this sweet spot (`cross_a.txt` / `cross_b.txt`), both objects were correctly assigned to their own trajectories, while the base Tora model on the same prompt and trajectories assigned one trajectory to the background (also observed with `citybase` vs `cityv2`). In these controlled cases the routed MGF is better than the unmodified model.

These results are demonstrated by the videos in `Generated_videos/tora_diffusers_videos/` (mapping in `promptTrajVideo.txt`).

---

## Repository & Branch Structure

Because no definitive performance boost was achieved, the `main` branch does not hold a modified final framework. Instead, our project history is preserved behaviorally:

* **`main` Branch:** Contains a comprehensive tracking markdown file, **`SUIVI.md`**. This file serves as our project logbook, detailing exactly what everyone tried, what they accomplished, and the precise timeline/dates of their experiments. It also contains a folder **Generated_videos** which stores mutiple videos generated and a file **`promptTrajVideo.txt`** with the pompt associated to the videos. 
* **Teammate Branches:** Each team member's isolated tests and individual code experiments remain archived across their respective feature branches so you can easily review what we tried.
---

## Setup & Inference Guide

To run video generation using this codebase, first complete the baseline environment setup and download the necessary weights according to the official Tora setup guide. 

Once your environment is ready, use the following production workflow to connect and execute generations:

### 1. Connect to the Server Cluster
Establish your SSH tunnel and connect to the remote workstation:
ssh <your_personal_ssh_keys>
ssh artishow_2026@137.194.176.64

### 2. Activate the environment
cd /data_slow/tora/Tora/diffusers-version
conda activate tora_diffusers

### 3. Execute Inference
python inference.py \
  --prompt "A squirrel gathering nuts." \
  --model_path ../../Tora/diffusers-version/ckpts/Tora_T2V_diffusers\
  --output_path output.mp4 \
  --generate_type t2v \
  --point_path ../sat/trajs/pause.txt \
  --enable_model_cpu_offload \
  --enable_slicing \
  --enable_tiling

### 4. Retrieve your video file
scp -J <your_personal_ssh_keys> artishow_2026@137.194.176.64:/data_slow/tora/Tora/diffusers-version/output.mp4 .



## Graphical User Interface

see folder `graphical_user_interface`

As a complementary side project, a desktop application was developed to simplify the use of Tora and make trajectory-controlled video generation more accessible. Built with `PySide6`, the interface provides an interactive 256×256 drawing canvas where users can create trajectories either freehand or through predefined geometric shapes (circle, square, triangle, and line). The application automatically resamples trajectories to a configurable number of points and allows users to preview, copy, or export them in the format expected by Tora.

Beyond trajectory creation, the GUI integrates the complete inference workflow. Through an SSH/SFTP connection (with `Paramiko`) to the Télécom Paris GPU cluster, it automatically uploads the generated trajectory and text prompt, launches Tora inference on the remote machine, monitors generation progress, and downloads the resulting video once completed.
This eliminates the need for manual command-line interaction, file transfers, and remote execution steps, providing a streamlined end-to-end environment for experimenting with trajectory-guided video generation.

![demoguiapp](graphical_user_interface/demo_gui_app.png)


