# SISL


<!DOCTYPE html>
<html>
    <body>
        <div class="env-grid">
            
            <a href="multiwalker">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/sisl_multiwalker.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Multiwalker</span>
                    </div>
                </div>
            </a>
    

            <a href="pursuit">
                <div class="env-grid_\_cell">
                    <div class="cell_\_image-container">
                        <img src="../../_images/sisl_pursuit.gif">
                    </div>
                    <div class="cell_\_title">
                        <span>Pursuit</span>
                    </div>
                </div>
            </a>
    
        </div>
        
    </body>
</html>
    
The SISL environments are a set of three cooperative multi-agent benchmark environments, created at SISL (Stanford Intelligent Systems Laboratory) and released as part of “Cooperative multi-agent control using deep reinforcement learning.” The code was originally released at: [https://github.com/sisl/MADRL](https://github.com/sisl/MADRL)

## Installation

The unique dependencies for this set of environments can be installed via:

```bash
pip install 'pettingzoo[sisl]'
```

Please note that we’ve made major bug fixes to all environments included. As such, we discourage directly comparing results on these environments to those in the original paper.

If you use these environments, please additionally cite:

```default
@inproceedings{gupta2017cooperative,
  title={Cooperative multi-agent control using deep reinforcement learning},
  author={Gupta, Jayesh K and Egorov, Maxim and Kochenderfer, Mykel},
  booktitle={International Conference on Autonomous Agents and Multiagent Systems},
  pages={66--83},
  year={2017},
  organization={Springer}
}
```
