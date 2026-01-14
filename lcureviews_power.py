import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def plot_power(lightname, powers, labels, redbars=None, orientation="vertical"):

    fig, ax = plt.subplots()
    pos = np.arange(len(powers))

    if orientation == "horizontal":
        bars = ax.barh(pos, powers, align='center', color='blue')
        if max(powers) < 2000:
            ax.set_xlim(right=2000)
            ax.set_xticks([0, 500, 1000, 1500, 2000])
        else:
            ax.set_xlim(right=3000)
            ax.set_xticks([0, 500, 1000, 1500, 2000, 2500, 3000])

        for index in redbars:
            bars[index - 1].set_color("red")
            
        ax.set_ylim(bottom=-1, top=len(powers))
        plt.yticks(np.arange(len(labels)), labels, rotation="vertical")
        plt.xlabel("Power (mW)", fontsize=18)
        ax.tick_params(direction="in", left=False, right=False, top=True, labelsize=18)
        filename = lightname + "_Powers_Horizontal.png"

    else:
        bars = ax.bar(pos, powers, align='center', color='blue')
        if max(powers) < 2000:
            ax.set_ylim(2000)
            ax.set_yticks([0, 500, 1000, 1500, 2000])
        else:
            ax.set_ylim(3500)
            ax.set_yticks([0, 500, 1000, 1500, 2000, 2500, 3000, 3500])

        for index in redbars:
            bars[index - 1].set_color("red")

        #Set the same scale for everything for now...
        ax.set_ylim(3500)
        ax.set_yticks([0, 500, 1000, 1500, 2000, 2500, 3000, 3500])

        ax.invert_yaxis()
        ax.set_xlim(-1, len(powers))
        plt.xticks(np.arange(len(labels)), labels, rotation="vertical")
        plt.ylabel("Power (mW)", fontsize=18)
        ax.tick_params(direction="in", left=True, right=True, top=False, labelsize=12)
        filename = lightname + "_Powers_Vertical.png"

    # Currently need to adjust the bar label font size depending on the number of bars being shown
    plt.bar_label(bars, label_type='center', color='white', fontsize=16, fontweight='bold')

    plt.tight_layout()
    plt.subplots_adjust(wspace=0)

    plt.savefig(fname="outputs/totalpower/"+filename, dpi=300)
    plt.close()

def main():
    plot_power()
    
if __name__ == "__main__":
    main()