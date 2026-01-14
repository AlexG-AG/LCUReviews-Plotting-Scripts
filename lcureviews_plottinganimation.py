import matplotlib.pyplot as plt
import numpy as np
import matplotlib.animation as animation
import glob
import os

def make_plot(filename, xlist, ylist, axislabels=["X-Axis", "Y-Axis"]):

        # Set x-axis range
        xstart, xfinal = 0, 10

        ystart = -1
        yfinal=1000
        for ydata in ylist: # Redo this sometime
            if max(ydata) < 110:
                yfinal = 110
                break
            if max(ydata) > 4000:
                yfinal = 5000
                break
            if max(ydata) > 3000:
                yfinal = 4000
                break
            if max(ydata) > 2000:
                yfinal = 3000
                break
            if max(ydata) > 1000:
                yfinal = 2000

        # Need to find first xrange value, unfinished
        # Try and get the index of the first and last xrange values, for calculating the correct number of frames
        lastframe=0
        for xdata in xlist:
            frame = np.argmin(np.abs([x - xfinal for x in xdata]))
            if frame > lastframe:
                lastframe = frame

        # Give a little bit of delay at the end of the animation loop
        lastframe+=15

        fig = plt.figure()
        ax = plt.axes()

        ax.tick_params(direction="in", right=True, top=True, labelsize=12)
        ax.set_xlim(xstart, xfinal)
        ax.set_ylim(ystart, yfinal)
        plt.xlabel(axislabels[0], fontsize=18)
        plt.ylabel(axislabels[1], fontsize=18)
        plt.grid(axis='y', linestyle='--')
        
        lines = []
        for i in range(len(xlist)):
            if len(xlist) == 1:
                series = ax.plot([], [], 'o-', color="blue", label="Normal")[0]
            if len(xlist) > 1 and i == 0:
                series = ax.plot([], [], 'o-', color="red", label="High")[0]
            if len(xlist) > 1 and i == 1:
                series = ax.plot([], [], 'o-', color="blue", label="Normal")[0]
            lines.append(series)

        def init():
            for line in lines:
                line.set_data([], [])
            return lines

        def update(frame):
            for i, line in enumerate(lines):
                line.set_data(xlist[i][:frame], ylist[i][:frame])
                line.set_linewidth(3)
            return lines
        
        ani = animation.FuncAnimation(fig, update, init_func=init, frames=lastframe, interval=200, blit=True)

        ax.legend(loc="upper right", frameon=False)

        plt.tight_layout()
        plt.subplots_adjust(wspace=0)
        ani.save(filename="outputs/pod/"+filename+".gif", writer="pillow")

def make_percentage(filename, xlist, ylist, axislabels):
    yirr = []
    for ydata in ylist:
        yirr.append([(y/ydata[0])*100 for y in ydata]) # Calculate the percentage reduction
    filename += "_Percentage"

    make_plot(filename, xlist, yirr, axislabels)

def make_irradiance(filename, xlist, ylist, axislabels):
    yirr = []
    for ydata in ylist:
        yirr.append([y/(0.3*0.3*np.pi) for y in ydata]) # Calculate the irradiance
    filename += "_Irradiance"

    make_plot(filename, xlist, yirr, axislabels)
    
def load_files():
    #Loads files with similar pattern filenames together, for plotting multiple light modes together. Currently loops too many times when reading multiple similar files
    directory = os.fsencode(os.getcwd())
    for file in os.listdir(directory):
        filename = os.fsdecode(file) 
        if filename.endswith('.txt'):
            lightmodes = glob.glob(filename.split("_")[0] + "_PoD_*.txt")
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
            make_plot(filename.split("_")[0] + "_PoD", xlist, ylist, ["Distance (mm)", "Power (mW)"])
            make_percentage(filename.split("_")[0] + "_PoD", xlist, ylist, ["Distance (mm)", "Percentage of Max Power (%)"])
            make_irradiance(filename.split("_")[0] + "_PoD", xlist, ylist, ["Distance (mm)", "Irradiance (mW/$cm^2$)"])

def main():
    load_files()

if __name__ == "__main__":
    main()

