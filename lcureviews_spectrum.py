import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import glob
import os

def plot_spectrum(filename, xlist, ylist):

    fig, ax = plt.subplots()

    for i in range(len(xlist)):
        if len(xlist) == 1:
            ax.plot(xlist[i], ylist[i], color="white", linestyle="-", label="Normal")
        if len(xlist) > 1 and i == 0:
            ax.plot(xlist[i], ylist[i], color="white", linestyle="--", label="High")
        if len(xlist) > 1 and i == 1:
            ax.plot(xlist[i], ylist[i], color="white", linestyle="-", label="Normal")

    ax.tick_params(direction="in", right=True, top=True, labelsize=12)
    ax.set_xticks([350, 400, 450, 500, 550])
    ax.set_xlim(350, 550)

    # Just set the y-scale manually for now, so that every light spectrum uses the same scale
    """
    ymax = 0
    for i in range(len(ylist)):
        if max(ylist[i]) > ymax:
            ymax = max(ylist[i])
    ax.set_ylim(-2, ymax+5)
    """
    ax.set_ylim(-2, 120)

    blue_rect = patches.Rectangle((420, ax.get_ylim()[0]),
                ax.get_xlim()[1] - 420,
                ax.get_ylim()[1] - ax.get_ylim()[0],
                facecolor="#3737fd", zorder=-1)

    violet_rect = patches.Rectangle((350, ax.get_ylim()[0]),
                420 - 350,
                ax.get_ylim()[1] - ax.get_ylim()[0],
                facecolor="#8851ff", zorder=-1)

    ax.add_patch(blue_rect)
    ax.add_patch(violet_rect)

    plt.xlabel("Wavelength (nm)", fontsize=18)
    plt.ylabel("Spectral Radiant Flux (mW/nm)", fontsize=18)

    ax.legend(loc="upper right", frameon=False, labelcolor="white")

    plt.tight_layout()
    plt.subplots_adjust(wspace=0)

    plt.savefig(fname="outputs/spectrum/"+filename+".png", dpi=300)
    plt.close()

def load_files():
    #Loads files with similar pattern filenames together, for plotting multiple light modes together. Currently loops too many times when reading multiple similar files
    directory = os.fsencode(os.getcwd())
    for file in os.listdir(directory):
        filename = os.fsdecode(file) 
        if filename.endswith('.txt'):
            lightmodes = glob.glob(filename.split("_")[0] + "_Spectrum_*.txt")
            xlist=[]
            ylist=[]
            for lm in lightmodes:
                xdata=[]
                ydata=[]
                with open(lm) as f:
                    for line in f:
                        data = line.split()
                        xdata.append(float(data[0]))
                        ydata.append(float(data[1])/1000) # Convert to milliWatts
                    xlist.append(xdata)
                    ylist.append(ydata)
            plot_spectrum(filename.split("_")[0] + "_Spectrum", xlist, ylist)

def main():
    load_files()
    
if __name__ == "__main__":
    main()