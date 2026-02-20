## Planning



```mermaid
%%{init: { 'theme': 'default', 'gantt': { 'leftPadding': 150 } } }%%
gantt
title Point d'évaluations
dateFormat DD/MM/YYYY
excludes weekends
axisFormat %e %b %y
tickInterval 1month
weekday monday
todayMarker off
 
section Encadrant-Tuteur
Planning: milestone, 24/02/2026, 1d
Mi-Projet: milestone, 07/04/2026, 18/04/2026
Fin de projet: 22/06/2026, 26/06/2026

section Étudiants
 Meeting:m1, 11/02/2026, 1d
 Meeting:m2, 20/02/2026, 1d
 Introductory Exploration:a1, 11/02/2026, 25/02/2026
 Meeting:m3, 26/02/2026, 1d
 Advanced Exploration:a2, 26/02/2026, 13/03/2026
 Model testing: a3, 14/03/2026, 26/03/2026
 Meeting: m4, 24/04/2026, 1d
 Improving model: a4, 27/03/2026, 50d
 Checkpoint : milestone, 15/05/2026, 1d

section COPIL/Étudiants
Audit P2P: milestone, 22/05/2026, 1d
section COPIL
SUIVI.md-Avril: milestone, 30/03/2026, 1w
git-Avril: milestone, 30/03/2026, 1w
Rapport "Enjeux": milestone, 08/05/2026, 1d
SUIVI.md-Mai: milestone, 10/05/2026, 1w
git-Mai: milestone, 10/05/2026, 1w
Livraison poster: milestone, 17/06/2026, 1d
SUIVI.md-Juin: milestone, 26/06/2026, 1d
git-Juin: milestone, 26/06/2026, 1d
section Professeurs
Présentation Hall: milestone, 26/06/2026, 1d

```
# Details

## Introductory Exploration (11/02 - 25/02)

#### 11/02: Meeting with Ms. Messaoud

#### 11/02 - 20/02: [PyTorch Tutorial](https://docs.pytorch.org/tutorials/beginner/basics/intro.html), [MIT DeepLearning Course](https://introtodeeplearning.com/2025/index.html), [Illustrated transformer](https://jalammar.github.io/illustrated-transformer/)

#### 20/02: Meeting with Ms. Messaoud

#### 20/02 - 25/02: [Diffusion models](https://youtu.be/T0Qxzf0eaio?si=euvikvQOcyiTBP3g), [Self supervised learning](https://www.youtube.com/watch?v=s6xh6oKq1C0)

## Advanced Exploration (26/02 - 13/03)

#### 26/02 - 13/03: [Tora paper](https://openaccess.thecvf.com/content/CVPR2025/papers/Zhang_Tora_Trajectory-oriented_Diffusion_Transformer_for_Video_Generation_CVPR_2025_paper.pdf)

## Testing model and signals (14/03 - 26/03)
#### Either we continue with the Tora paper or we change to a new paper/model - to be decided with Ms.Messaoud

#### Testing failure cases, small modifications of control signals

## Improving model (27/03 - 15/05)
#### Trying to improve interactions with different objects

#### 24/04: Online meeting because of holiday and exam session
#### 15/05 : Checkpoint to decide if we want to do a little bit of fine tuning