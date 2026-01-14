import numpy as np
import datetime
import glob
import os

def average_irradiance(total_power, tipsize):
    avg_irr = []
    for power in total_power:
        radius = (tipsize/10)/2
        avg_irr.append(round(power/(radius*radius*np.pi), 1))

    return avg_irr

def peakpos_power(model):
    #Loads files with similar pattern filenames together, for plotting multiple light modes together. Currently loops too many times when reading multiple similar files
    directory = os.fsencode(os.getcwd())
    for file in os.listdir(directory):
        filename = os.fsdecode(file) 
        if filename.split("_")[0] == model and filename.endswith('.txt'):
            lightmodes = glob.glob(filename.split("_")[0] + "_Spectrum_*.txt")
            modes=[]
            wavelist=[]
            fluxlist=[]
            for lm in lightmodes:
                no_extension = lm.split(".")[0] # Remove file extension
                modes.append(no_extension.split("_")[2])
                xdata=[]
                ydata=[]
                with open(lm) as f:
                    for line in f:
                        data = line.split()
                        xdata.append(float(data[0]))
                        ydata.append(float(data[1])/1000) # Convert to milliWatts
                    wavelist.append(xdata)
                    fluxlist.append(ydata)

    # Find 350-420, 420-550 index ranges
    peakpos = []
    peakpowers = []
    for i in range(len(wavelist)):
        mode_wave = wavelist[i] # Wavelength data associated with the given curing mode
        w350, w420, w550 = 0, 0, 0
        for w in range(len(mode_wave)):
            if mode_wave[w] >= 350:
                w350 = w
                break
        for w in range(len(mode_wave)):
            if mode_wave[w] >= 420:
                w420 = w
                break
        for w in range(len(mode_wave)):
            if mode_wave[w] >= 550:
                w550 = w
                break
        
        # Find peak positions
        vpeakmax = 0
        bpeakmax = 0
        vpeakindex = 0
        bpeakindex = 0
        mode_flux = fluxlist[i] # Flux data associated with the given curing
        for w in range(w350, w420):
            if mode_flux[w] > vpeakmax:
                vpeakindex = w
                vpeakmax = mode_flux[w]
        for w in range(w420, w550):
            if mode_flux[w] > bpeakmax:
                bpeakindex = w
                bpeakmax = mode_flux[w]
        peakpos.append([round(mode_wave[vpeakindex], 1), round(mode_wave[bpeakindex], 1)]) # Append the wavelength where the radiant flux is a maximum

        # Calculate power from 350-420 and 420-550
        bluepower = 0
        violetpower = 0
        for w in range(w350, w420):
            width = mode_wave[w+1] - mode_wave[w]
            height = (mode_flux[w+1] + mode_flux[w])/2
            violetpower += width*height

        for w in range(w420, w550):
            width = mode_wave[w+1] - mode_wave[w]
            height = (mode_flux[w+1] + mode_flux[w])/2
            bluepower += width*height

        peakpowers.append([round(violetpower, 1), round(bluepower, 1)])

    return modes, peakpos, peakpowers

def podreduction(model):
    #Loads files with similar pattern filenames together, for plotting multiple light modes together. Currently loops too many times when reading multiple similar files
    directory = os.fsencode(os.getcwd())
    for file in os.listdir(directory):
        filename = os.fsdecode(file) 
        if filename.split("_")[0] == model and filename.endswith('.txt'):
            lightmodes = glob.glob(filename.split("_")[0] + "_PoD_*.txt")
            modes=[]
            pod=[]
            for lm in lightmodes:
                no_extension = lm.split(".")[0] # Remove file extension
                modes.append(no_extension.split("_")[2])
                ydata=[]
                with open(lm) as f:
                    for line in f:
                        data = line.split()
                        ydata.append(float(data[1])/1000) # Convert to milliWatts
                    pod.append(ydata)

    reductions = []
    for i in range(len(pod)):
        p0 = pod[i][0]
        p5 = pod[i][5]
        p10 = pod[i][10] # Get the power at 0, 5 and 10mm distance

        reduction5mm = round(100 - (p5/p0)*100, 1)
        reduction10mm = round(100 - (p10/p0)*100, 1)

        pair = [reduction5mm, reduction10mm]
        reductions.append(pair)

    return modes, reductions

def generate_report(model="LCU", sn="12345", modes=["Normal", "High"], total_power=[1000, 2000], tip_guide=[10, 8.5]):
    report = f"Light Type: LED\nLight Model (S/N): {model} ({sn})\nLight Modes: "
    report += f"{modes}"
    report += f"\nLight Tip/Guide: {tip_guide[0]}mm / {tip_guide[1]}mm\n"
    today = datetime.date.today()
    report += f"Date: {today}\n\n"

    report += f"Irradiance Reduction at Distance:\n"
    podmodes, reductions = podreduction(model)
    for i in range(len(podmodes)):
        report += f"{podmodes[i]} - 5mm: {reductions[i][0]}%, 10mm: {reductions[i][1]}%\n"

    report += "\nTotal Power Output:\n"
    for i in range(len(podmodes)):
        report += f"{podmodes[i]}: {total_power[i]}mW\n"

    report += f"\nSpectral Radiant Power:\n"
    modes, peakpos, peakpowers = peakpos_power(model)
    report += f"Violet Range:\n"
    for i in range(len(modes)):
        report += f"{modes[i]}: {peakpowers[i][0]}mW @ {peakpos[i][0]}nm\n"
    report += f"Blue Range:\n"
    for i in range(len(modes)):
        report += f"{modes[i]}: {peakpowers[i][1]}mW @ {peakpos[i][1]}nm\n"

    report += f"\nIrradiance:\nManufacturer Stated:\nAverage:\n"
    avg_irr = average_irradiance(total_power, tip_guide[1])
    for i in range(len(modes)):
        report += f"{modes[i]}: {avg_irr[i]}mW/cm\u00b2\n"
    report += "\nManufacturer Site:"

    print(report)

def main():
    generate_report()
    
if __name__ == "__main__":
    main()