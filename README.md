<div align="center">

<h1><img src="assets/logo.svg" width="84" align="middle" alt="DriveTutor icon: a tutor robot and a student robot in a car"> DriveTutor</h1>

### Harnessing Frontier Models for Closed-Loop Driving

[Rodrigue de Schaetzen](https://rdesc.dev)<sup>\*1,2,3</sup> ·
[Adam Sigal](https://scholar.google.com/citations?user=XPApcFIAAAAJ&hl=en)<sup>\*1</sup> ·
[Xingcheng Zhou](https://xingchengzhou.com)<sup>4</sup> ·
[Dmitriy Rivkin](https://scholar.google.com/citations?user=YZMnju8AAAAJ&hl=en)<sup>1</sup> ·
[Edoardo Palladin](https://scholar.google.com/citations?user=5ngCg7MAAAAJ&hl=en)<sup>1,5</sup><br>
[Roger Girgis](https://scholar.google.com/citations?user=mBLay8oAAAAJ&hl=en)<sup>1</sup> ·
[Luke Rowe](https://rluke22.github.io)<sup>2,3</sup> ·
[Liam Paull](https://liampaull.ca)<sup>2,3,6</sup> ·
[Mario Bijelic](https://scholar.google.com/citations?user=aJV5jRYAAAAJ&hl=en)<sup>1,7</sup> ·
[Felix Heide](https://www.cs.princeton.edu/~fheide/)<sup>1,7</sup>

<sup>1</sup>Torc Robotics · <sup>2</sup>Mila · <sup>3</sup>Université de Montréal · <sup>4</sup>Technical University of Munich ·
<sup>5</sup>Zuse Institute Berlin · <sup>6</sup>CIFAR AI Chair · <sup>7</sup>Princeton University<br>
<sup>\*</sup>Equal contribution

[![Project page](https://img.shields.io/badge/Project-page-1F5F63)](https://torc-ai.github.io/DriveTutor)
![Paper: coming soon](https://img.shields.io/badge/Paper-coming%20soon-lightgrey)
![arXiv: coming soon](https://img.shields.io/badge/arXiv-coming%20soon-lightgrey)

</div>

**DriveTutor** is a harness of driving skills that can be used with any multimodal LLM to generate demonstrations for difficult scenarios with no existing expert trajectories. The skills are discovered from the model's own failures in closed-loop simulation, and the resulting trajectories and reasoning are distilled into a compact driving policy that runs without the LLM.

<p align="center">
  <img src="assets/overview.webp" width="100%" alt="Overview. (a) Skill discovery: the agent's failures lead to proposals and hypotheses, which are ranked and tested in experiments before entering the skill library. (b) Teacher-student distillation: trajectories and reasoning from the teacher train a compact student by behavior cloning.">
</p>

## Release Plan

- [x] **2026/12:** Project page and teaser.
- [ ] **2026/12:** Paper on arXiv.
- [ ] **TBA:** DriveTutor harness and skill library (teacher).
- [ ] **TBA:** Teacher demonstrations data (trajectories and reasoning).
- [ ] **TBA:** Student training code and checkpoints.

## Citation

```bibtex
@article{deschaetzen2026drivetutor,
  title   = {Harnessing Frontier Models for Closed-Loop Driving},
  author  = {de Schaetzen, Rodrigue and Sigal, Adam and Zhou, Xingcheng and
             Rivkin, Dmitriy and Palladin, Edoardo and Girgis, Roger and
             Rowe, Luke and Paull, Liam and Bijelic, Mario and Heide, Felix},
  journal = {arXiv preprint},
  year    = {2026}
}
```
