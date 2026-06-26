## Introductory Exploration (11/02 - 25/02)

#### 11/02
First meeting with Ms. Messaoud

#### Week 1 (13/02 - 20/02)
- Everyone : Get familiar with the fundamental concepts behind video diffusion models : [introduction to Deep Learning from the MIT](https://introtodeeplearning.com/2025/index.html), [Transformers](https://jalammar.github.io/illustrated-transformer/) and video diffusion models.

#### 20/02
- Nadir: Mise à jour PLANNING.md

#### 20/02 - 13/03
- Maximilien : followed the Python PyTorch tutorial at https://docs.pytorch.org/tutorials/beginner/basics/intro.
- Laorine and Nadir : Started reading the Tora paper

#### 13/03
- Meeting to answer questions and plan the reading of the article https://openaccess.thecvf.com/content/CVPR2025/papers/Zhang_Tora_Trajectory-oriented_Diffusion_Transformer_for_Video_Generation_CVPR_2025_paper.pdf

#### 13/03 - 19/03

- Salim: started reading the Tora paper in order to present it.

- Everyone : detailed reading of the article and preparation of article presentations on questions such as :
  - Precise problem statement. input? output?
  - Detailed explanation of proposed method. 
  - Experiment: what is the dataset, evaluation metrics. Any ideas about what is left to do?

#### 19/03:
- Everyone: - Provided our presentation in front of Ms.Messaoud.
            - Tried to generate our first video from a prompt with the tora model after beeing provided an acces to GPUs in a remote machine by Ms.Messaoud and cloning in it the tora github repository.


#### 21/03:
- Salim: Tried unsuccessfully to debug our virtual environment in order to generate our first video after noticing a versioning problem between the Pytorch and Intel MKL libraries.

#### 27/03:
We realised that the space in the root is 98% used. We moved to another folder called `data_slow` (the name is really appropriate but at least only 15% is used).
- Laorine : helped with the initialisation of the repo on the virtual machine

- Nadir : Was able to download all the requirements but generating a video takes to much RAM that we do not have.

#### 3/04:
- Laorine : Found a diffusers-version of Tora which is supposed to use way less VRAM. Encounterd a problem with ssh connection while downloading the weights. Was not able to reconnect for a few hours. 

#### 10/04:
Ms Messaoud tried to get us more RAM but it was not possible with the school. She showed us a new paper [Go-with-the-Flow](https://github.com/Eyeline-Labs/Go-with-the-Flow/)  which is supposed to be simpler and lighter.
- Laorine : Installed the local version of the new paper. Unfortunately the virtual machine interupts the creation of the interface.

- Salim and Maximilien : Successfully installed the local version of Go-with-the-Flow on their PC as it is not supposed to use any GPU. Then, tried to make it work on the machine.

- Nadir and Laorine : Tried to install again the weights for the diffusers-version of the Tora paper.

#### 11/04:
- Laorine : The diffusers version works (yayy), did the first video generation.

#### 16/04:
- Nadir : Tried to optimize generation process with SageAttention. Used tools to restrain every package to versions before a certain date to install everything correctly, or install package one by one, but there were still some problems, it said that our graphic card isn't supported, but actually it should be supported. 


#### 05/05:
- Laorine : Did an how to so that everyone can know test and generate videos
- Salim: (2pm to 4pm) Successfully generate a second squirrel video (after the first one by Laorine) with another trajectory (circle) in order to see some patterns.
         (6pm) With the circle trajectorry, the squirrel has five toes on its front paw (instead of four) and two tails. Moreover, when it moves, a third hind leg appears.
         (8pm) I generated two videos of a boxer dodging a hit and landing an uppercut with respectively a short prompt "A boxer who dodges and then lands an uppercut." and a more detailed one "A muscular boxer in a dimly lit boxing ring, wearing red gloves and black shorts, dodges a left hook by quickly slipping his head to the right, then immediately counters with a powerful right uppercut to the opponent's chin. The impact sends sweat flying, slow motion, dynamic low-angle camera, dramatic cinematic lighting with rim lights, 4K, high detail, smooth motion." in order to see the influence of the prompt.
         Conclusion: with a prompt that now includes more details about the desired object, its movements, and the camera movements, the generated video contains far fewer patterns and produces fewer unrealistic elements.


- Maximilien : I tried to get the "Go-with-the-flow" AI working. It failed because the remote machine tries to open a window even though it doesn't have a screen. I tried using `VcXsrv` (`Xlunch`) and VS Code Remote SSH to send the display data to my PC, but I got a display error (the data sending is probably blocked by `X11Forwarding` being set to no on the remote machine).

#### 06/05:
- Laorine : generated different videos with two animals and two trajectory in order to find the failure cases of the model for a multi object animation.

#### 13/05 :
- Nadir: Generated videos with more simple trajectories which intersects. In both case, one of the trajectories is ignored, even so these trajectories are simple (spiral and line).

- Maximilien : Local creation of the animation model's graphical interface (requiring a screen but not a graphics card). The idea is to run it on the remote machine's GPU using the generated data to launch the video stream. An attempt was made to install the model, but numerous dependency issues arose (`py3nvml`, `psutil`, even a font: `Zilla Slab`...). The Go-With-The-Flow AI was abandoned.

- Everyone : braistorming on the possible upgrades of the model. We cannot change anything that would need to train again because we do not have the capacity to do so (not enough GPU). The main problem with this model is when there are two trajectories. It can sometime work if the 2 trajectories do not cross. But otherwise the main problem is that the model has some difficulties attributing a trajectory to each objects (cf exemples in generated videos). ere are different possibilities : 
  - smoothing the trajectory in order to hope for a better flow.
  - change the speed of the objects to avoid collisions
  - apply repulsive forces to avoid collisions
  - we are trying some prompt engineering but for now it does not work
  - we are also trying to change the noise at the beginning to see its effects. 


#### 20/05 :
- Laorine : Tried to describe the trajectory in the prompt in order to help the model assign to each object its own trajectory. It does not work. This shows that prompt engineering will probably not help us to upgrade the model.
Did an easy set up of our git in the VM so that everyone can create his branch without impacting the original model.

#### 21/05 :
- Laorine : I realised that one of the reasons why the 2 trajectories tend to make the model feel lost is that it concatenates the 2 traj in one and applies a gaussian filter. In that case when 2 trajs are a little bit too close they become one and the model is not able to distinguish one from the other. I tried to change the parameters of the gaussian filter (size and sigma) and genreate many videos but the result is not good (either it can't distinguish the 2 trajs or the 2 trajs dissapear)

- Laorine, Nadir, Salim : meeting with Ms.Messaoud to ask her to help us and show her what we have so far. 

- Nadir : Tried to let one of the trajectories be handled by the text input. The model wasn't able to figure out which object was assigned to the remaining trajectory and assigned a sort of plane with balloon strings to the spiral trajectory (the plane was supposed to fly in a straight line). The balloon only appeared in the end, in the background.

#### 22/05 :
- Laorine, Nadir, Salim : 2nd meeting with Ms.Messaoud. She had time to come up with a potential solution in order to distinguish one traj from the other.

- Laorine : Did a first try in modifying all the inference code in order to implement Ms.Messaoud solution. The first video generated was not good but I need to generate more videos in order to understand what is wrong.

#### 25/05 :
- Nadir : Generation of a video using an already used prompt to check if the model is still working fine. Some previous generation were a little strange with a style too simple, almost bugged. I also started to adapt the model to what Ms Messaoud asked us, and finished to adapt inference.py, traj_utils.py and transformer_3d.py.

- Laorine : Worked over the week-end on trying to understand better why the new method does not work. Asked the supervisor for help.

#### 26/05 :
- Nadir : Finished the implementation of Ms Messaoud's proposition. Two videos have been generated using this new model without any problem during the process, but both of them aren't that great. The first video only shows one object, while the second messes up with the two objects. (plane_and_balloonV2N.mp4, twoSquirrelsV2N.mp4)

#### 04/06 :
- Laorine : The supervisor answerd my questions. I worked with her all day via a chat in order to debug the new method. The more we dig into it the more we realize that the masks that we implemented seem to destabilizes too much the model. We are thinking about making the final presentation about prooving why it does not work without retraining.

#### 09/06 :
- Nadir : Tried to implement the trajectory by converting the optical flow into RGB before transforming it into tensor. Didn't work at all, it crashed at each step and wasn't adapted to the model. Every modification has been reverted to a previous state of the git branch.

#### 10/06 :
- Nadir: Since Ms. Messaoud suggested that the issue of the ignored trajectory could be linked to a significant difference between the spatial areas covered by the two trajectories, I tried to generate 3 videos using two straight lines of the same length: one horizontal and one vertical. Each video used Ms. Messaoud's formula for the MGF.

  - autumn.mp4: One trajectory was meant to be assigned to a bird and the other to a leaf. However, only the leaf's trajectory was correctly assigned; the bird was also falling rather than flying, and the second trajectory appeared to be assigned to the background.

  - city.mp4: The drone and train movements were correctly generated without any issues. However, the train could arguably be perceived as a form of background, which might explain why it worked in this case but not in the others.
    
  - parachute.mp4: Similar to autumn.mp4, even though I specified a still background in the prompt.

- Laorine : Tried again to add a background mask with a smaller noise. Did not work
- Maximilien : Creation of a 'maximilien' branch on GitLab. Generation of a video using Tora.

#### 12/06 :
- Laorine : Did a first version of the poster and sent it to Ms Messaoud.
- Nadir : Created the basic structure of the poster and converted every figure to vectorized format.

#### 13/06 :
- Maximilien : I began working on a graphical user interface. The concept involves asking the user to enter a prompt and draw a trajectory within an intuitive application. I assessed the feasibility of the objective and the tools required, and formalized the architecture to be used (interface, canvas, .txt trajectory file, SSH connection, file transfer, video playback).


#### 15/06 :
- Laorine : Ms Messaoud helped me rephrase some text on the poster. She then validated it and I was able to hand in the poster.

### 17/06 :
Salim : I decided to code a different implementation of ourseparated masks from Nadir and Laorine.

#### 22/06 : 
- Maximilien : Generated SSH keys to enable password-free access to the remote machine (allowing for automated connections within a Python script). Added public keys to the `authorized_keys` files on both the remote machine and the gateway. Configured the system for an SSH double-hop connection.
Selected `PySide6` for the GUI and `Paramiko` for automated SSH connections.
- Laorine : Tried changing the radius of the masks in order to debug and understand better where it is going wrong. I also normalized the masks in order to minimize the explosion or the disapearence of the objects. Did not see any significant change in the videos generated.
- Nadir : Tried to regenerate city.mp4 using the original Tora model. It appears that in this case, our model is better that Alibaba's. Then, tried to regenerate city.mp4 using my implementation with diagonal lines (cityv2.mp4): the issue of the second trajectory assigned to the background is still here.
- Salim : I continue to code an onther implementation of our separated masks.


#### 23/06 :
- Maximilien : Developed an initial GUI prototype. Implemented user options to either draw a trajectory freehand or use predefined shapes (circle, rectangle, triangle, line). Implemented sampling for user-drawn trajectories (retaining a specific number of points, typically between 20 and 100, to define the path). Implemented copy/paste functionality and trajectory export to .txt format as a sequence of points (the format required by Tora).
- Laorine : The real problem seems to really be about the background. This makes sense as the model was not train to generate only on masks that follow a trajecetory. I tried (again) the implementation of a background mask and made sure it was not taken into consideration in the trajectory merge. Still no significant change. I also did the Readme of the project to help the COPIL understand this repo.
- Nadir : Tried to implement mask normalization in two different ways and reimplement Ms. Messaoud's formula. I then tried to generate four videos using different parameters, but all of them had the same problems as before, whith on trajectory being assigned to the background. Even reducing the radius and variance of the mask hasn't been conclusive. The generated videos are in in tora_diffusers_videos folder. V4N and V5N correspond to two different mask normalization formula, then V4.1N and V5.1N correspond to the respective mask normalization formula but with a smaller radius and sigma.
- Salim : I have finished coding my other implementation of separated masks.


#### 24/06 :
- Maximilien : Created a `Generate` button designed to capture the user's prompt and trajectory, transfer them to the remote machine, execute the video generation command, and retrieve the resulting video to my local PC. Made multiple attempts to successfully make the execution of the command on the remote machine work.
Resolved a "conda not on PATH" error caused by the remote access setup.
The GUI functions but crashes once video generation is complete.
- Laorine : Maybe I focused to much on the traj_module (whe the method is mainly implemented). I tried to deal with the background mask before (in the transformer_3d) to try and stabilize it directly in the optical flow. Still no big changes.
- Nadir : Tried to generate videos using two trajectories based on wave.txt, rotated. This time, none of the two tractories has been assigned to the background. The first video, generated using the first mask normalization method, has one object that folllows correctly the trajectory, but the second one doesn't follow anything, and the trajectory seems to be completely ignored (garden1.mp4). But the the second video, using the second mask normalization method is a lot more promising. The two trajectories are assigned to objects, even if there is still a lot of confusion and replacement (garden2.mp4). I think that a trajectory that is too simple will be likelier to be assigned to the background because of the training data, while a more complex trajectory could be too difficult to be assigned to a single object. The goal would be to find a trajectory complex enough for an object to be assigned, while being simple enough to avoid too much problems.
- Salim : I was debugging my code.


#### 25/06 : 
- Nadir : Tried to generate a video using two trajectories (cross_a.txt and cross_b.txt) that are simple enough to not have too much problems, while being complex enough to not be assigned to the background. It's really promising, the two trajectories intersects, the two objects are well assigned to the respective trajectories without any issues. In addition, using the same prompt and trajectories with the base model seems to be worse, with one of the trajectories being assigned to the background as usual. Maybe our model is better ? Further investigations proved that our model is indeed better than Alibaba's on specific cases. Several videos have been generated using trajectories from this "sweet spot", and proved to be more effective than the base model.
- Maximilien : Multiple attempts to ensure the video displays correctly once generated and that the app does not freeze during generation.

#### 26/06 :
- Nadir : Generated more videos for the presentation, and updated the README.md to incorporate these new discoveries.

