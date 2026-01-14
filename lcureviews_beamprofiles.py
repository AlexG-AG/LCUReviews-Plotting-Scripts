import numpy as np
import matplotlib.pyplot as plt
from matplotlib import rcParams
from mpl_toolkits.axes_grid1 import make_axes_locatable
from matplotlib.font_manager import FontProperties
from copy import copy
import os
import re
import warnings
warnings.filterwarnings("ignore")

rcParams['font.family'] = 'sans-serif'
rcParams['font.sans-serif'] = 'Arial'
rcParams['axes.linewidth'] =  1.5
rcParams['ytick.major.width'] = 1.5

def fixfile(fname):
    lns = []
    with open(fname) as openfile:
        lines = openfile.readlines()
        
        for line in lines:
            if len(re.split('[0-9]+\.[0-9]+', line.strip())[0]) == 0:
                N_cols = line.strip().count(',')
                break
                
        for line in lines:
            n_nan = len(re.split('[0-9]+\.[0-9]+', line.strip())[0])
            numbers = line.strip()[n_nan:]
            n_number = numbers.count(',')
            ln_new = (n_nan * 'nan,') + numbers + ((N_cols - n_nan - n_number) * 'nan,') + '\n'
            lns.append(ln_new)
        if len(lines) < N_cols:
            lns.append('nan,' * N_cols + '\n')

    with open(fname[:-14]+'fixed.csv', 'w') as writefile:
        for ln in lns:
            writefile.write(ln)
    return None


def fix_all_in_direc():
    directory = os.fsencode(os.getcwd())
    i = 0
    for file in os.listdir(directory):
        filename = os.fsdecode(file)
        if filename.endswith('.ascii.csv'):
            i += 1
            fixfile(filename)
            print(f'Fixing {filename}.')
    print('Finished.')
    return None


def fix_one_file(filename):
    if filename.endswith('.ascii.csv'):
        fixfile(filename)
        print(f'Fixing {filename}.')
    print('Finished.')
    return None


def get_ncols(file):
    with open(file) as openfile:
        N = openfile.readline().count(',')
    return N


def get_I0(direc=None, get_maxN=False):
    
    if direc is not None:
        directory = os.fsencode(direc)
    else:
        directory = os.fsencode(os.getcwd())
    I0s = []
    Ns = []
    for file in os.listdir(directory):
        filename = os.fsdecode(file)
        if filename.endswith('_fixed.csv'):
            N_cols = get_ncols(filename)
            data = np.genfromtxt(filename, delimiter=',', usecols=np.arange(0, N_cols, 1), max_rows=N_cols)
            I0s.append(np.max(strip_nans(data)))
            Ns.append(N_cols)
    if get_maxN:
        return np.max(Ns)
    else:
        return np.max(I0s)


def get_max_Ncols(direc=None):
    if direc is not None:
        directory = os.fsencode(direc)
    else:
        directory = os.fsencode(os.getcwd())
    Ns = []
    
    if direc is not None:
        directory = os.fsencode(direc)
    else:
        directory = os.fsencode(os.getcwd())
    I0s = []
    for file in os.listdir(directory):
        filename = os.fsdecode(file)
        if filename.endswith('_fixed.csv'):
            N_cols = get_ncols(filename)
            data = np.genfromtxt(filename, delimiter=',', usecols=np.arange(0, N_cols, 1), max_rows=N_cols)
            I0s.append(np.max(strip_nans(data)))
    return np.max(I0s)
   
    
def strip_nans(data):
    corrected_data = []
    for d in data:
        d[np.isnan(d)] = 0.0
        corrected_data.append(d)
    return corrected_data
    

def import_data(light_name, distances=[0,5,10], nan2zero=True, padto=None, extrapad=0.1):
    
    # Import distance data
    imported_data = []
    for d in distances:
        light_d_file = light_name + f'_{d}mm_fixed.csv'
        N_cols = get_ncols(light_d_file)
        data = np.genfromtxt(light_d_file, delimiter=',', usecols=np.arange(0, N_cols, 1), max_rows=N_cols)
        data[np.isnan(data)] = 0.0
        imported_data.append(data)
        
    if padto is not None:
        N_max = padto
    else:
        N_max = np.max([d.shape[1] for d in imported_data])

    # Scale to N_max size
    padded_data = []
    N_extra = int(extrapad*N_max)
    for d in imported_data:
        nn = N_max - d.shape[1]
        if nn % 2 != 0:
            dn = np.pad(d, (int(nn/2) + 1 + N_extra, int(nn/2) + N_extra), constant_values=np.nan)
        else:
            dn = np.pad(d, (int(nn/2) + N_extra , int(nn/2) + N_extra), constant_values=np.nan)
        padded_data.append(dn)
    
    # Change all nan to zero
    if nan2zero:
        return strip_nans(padded_data)
    
    else:
        return padded_data


def pix2mm(data):
    return data * 0.014586 # Go to "Frame Info->Pixel Scale" in BeamGage, and convert that value from microns/pixel to mm/pixel. This value is affected by the optical scaling factor

def plot_n(light_name, distances=[0,5,10], label=None, saveplot=False, I0_same=False, padto=None, time=None, cmap='jet', direc=''):        
    n = len(distances)
    data = import_data(light_name, distances, extrapad=0.1, padto=padto, nan2zero=True)
    if time is not None:
        data = [d*time/1000 for d in data]
    xx = yy = pix2mm(np.arange(0, data[0].shape[0], 1))
    if not I0_same:
        I0s = []
        for d in data:
            I0s.append(np.ceil(d[~np.isnan(d)]/100)*100) # round up to nearest 100
        I0 = np.max(I0s)
    else:
        I0 = np.ceil(I0_same/100)*100 # round up to nearest 100
    palette = copy(plt.get_cmap(cmap))
    if I0 < np.max([np.max(d) for d in data]):
        palette.set_over('white', 1.0)
        xtnd = 'max'
    else:
        xtnd = 'neither'
    fig, ax = plt.subplots(1, n, figsize=(8.5,3), sharey=True)
    
    for axis in ax:
        axis.set_aspect('equal')
        axis.set_xticks([])
        axis.set_yticks([])
        
    for i in range(n):
        tmpdata = data[i]
        tmpdata[tmpdata < 0.1] = np.nan
        tmpdata[tmpdata > I0] = np.nan
        thisplot = ax[i].pcolor(xx, yy, tmpdata, vmin=0, vmax=I0, cmap=palette, rasterized=True)
        ax[i].annotate(f'{distances[i]} mm', xy=(0.025, 0.89), xycoords='axes fraction', color='k', fontsize=18)
        
        divider = make_axes_locatable(ax[i])
        cax = divider.append_axes('right', size='5%', pad=0.0)
        cb = fig.colorbar(thisplot, cax=cax, orientation='vertical', extend=xtnd)
        if i != n-1:
            fig.delaxes(fig.axes[-1])
    if time is not None:
        cb.set_label(r'Exposure (J/cm$^{\mathregular{2}}$)', fontsize=18)
    else:
        cb.set_label(r'Irradiance (mW/cm$^{\mathregular{2}}$)', fontsize=18)
    #sclbar_len = np.round(0.2*xx[-1]/2)*2 # 2% of x length; round to nearest 2
    sclbar_len = 5
    ax[0].plot([0.05*xx[-1], 0.05*xx[-1]+sclbar_len], [0.05*xx[-1], 0.05*xx[-1]], color='k', linewidth=2)
    ax[0].annotate(f'{int(sclbar_len)} mm', xy=(0.1*xx[-1]+sclbar_len, 0.025*xx[-1]), xycoords='data', color='k', fontsize=16)    
    
    if label is not None:
        ax[0].set_title(label, fontsize=18)
    else:
        ax[0].set_title(light_name, fontsize=18)
    
    cb.set_ticklabels([int(num) for num in cb.get_ticks()])
    
    #for axis in ax:
    #    axis.set_xticks(axis.get_xticks(), axis.get_xticklabels())
    #    axis.set_yticks(axis.get_yticks(), axis.get_yticklabels())

    plt.tight_layout()
    plt.subplots_adjust(wspace=0)
    
    if saveplot:
        #fig.savefig(direc+light_name+'.tiff', dpi=300)
        fig.savefig(direc+"outputs/beamprofile/"+label+'.pdf', dpi=600)
    plt.close()
    return None

def tooth_plot(light_name, distance=0, label=None, saveplot=False, I0_same=False, time=None, percent_increase=None, waverange=[], setscale=None, cmap='jet', direc=''):        
    data = import_data(light_name, [distance], extrapad=0.15)[0]

    if time is not None:
        data *= time/1000
    if percent_increase is not None:
        data += data*(percent_increase/100)
    
    xx = yy = pix2mm(np.arange(0, data[0].shape[0], 1))

    fig, ax = plt.subplots(1, 1, figsize=(3.5,3.5))

    img = plt.imread("assets/Tooth 3 Scaled for 14x14mm.jpeg")
    ax.imshow(img, extent=[0, 14, 0, 14])

    if setscale is not None:
        ax.set_xlim([0, setscale])
        ax.set_ylim([0, setscale])
        ax.set_aspect('equal')
        centerindex = round((len(xx) - 1)/2)
        xx += setscale/2 - xx[centerindex]
    else:
        ax.set_aspect('equal')

    plt.tick_params(which="both", bottom=True, left=True, labelbottom=True, labelleft=True)
    ax.set_xticks([0,2,4,6,8,10,12,14])
    ax.set_xticks([1,3,5,7,9,11,13], minor=True)
    ax.set_yticks([2,4,6,8,10,12,14])
    ax.set_yticks([1,3,5,7,9,11,13], minor=True)

    if not I0_same:
        I0 = np.ceil(np.max(data[~np.isnan(data)])/100)*100
    else:
        I0=I0_same

    tmpdata = data
    tmpdata[tmpdata < 0.1] = np.nan
    tmpdata[tmpdata > I0] = np.nan

    thisplot = ax.pcolor(xx, yy, tmpdata, vmin=0, vmax=I0, cmap=cmap, rasterized=True, antialiased=True, alpha=0.42)
    #ax.annotate(f'{distance} mm', xy=(0.025, 0.89), xycoords='axes fraction', color='k', fontsize=18)

    if (waverange):
        ax.annotate(f'{waverange[0]}nm - {waverange[1]}nm', xy=(0.025, 0.025), xycoords='axes fraction', color='k', fontsize=12)
    
    divider = make_axes_locatable(ax)
    cax = divider.append_axes('right', size='5%', pad=0.0)
    cb = fig.colorbar(thisplot, cax=cax, orientation='vertical')
    if time is not None:
        cb.set_label(r'Exposure (J/cm$^{\mathregular{2}}$)', fontsize=18)
    else:
        cb.set_label(r'Irradiance (mW/cm$^{\mathregular{2}}$)', fontsize=18)
    #sclbar_len = np.round(0.2*xx[-1]/2)*2 # 2% of x length; round to nearest 2
    sclbar_len = 6
    #ax.plot([0.4*xx[0], 0.4*xx[0]+sclbar_len], [1.0*xx[-1], 1.0*xx[-1]], color='k', linewidth=2)
    #ax.plot([3, 3+sclbar_len], [1.0*xx[-1], 1.0*xx[-1]], color='k', linewidth=2)
    #ax.annotate(f'{int(sclbar_len)} mm', xy=(0.01*xx[-1]+sclbar_len, 0.025*xx[-1]), xycoords='data', color='k', fontsize=16)    
    #ax.annotate(f'{int(sclbar_len)} mm', xy=(0.1*xx[-1]+sclbar_len, 0.025*xx[-1]), xycoords='data', color='k', fontsize=16)    
    
    if label is not None:
        ax.set_title(label, fontsize=12)
    else:
        ax.set_title(light_name, fontsize=12)
    
    cb.set_ticklabels([int(num) for num in cb.get_ticks()])

    #plt.tight_layout()
    plt.subplots_adjust(wspace=0)

    if saveplot:
        #fig.savefig(direc+light_name+'.tiff', bbox_inches="tight", dpi=600)
        fig.savefig(direc+"outputs/beamprofile/"+label+'_Tooth.jpg', bbox_inches="tight", dpi=600)
    plt.close()
    return None

def plot_one(light_name, distance=0, label=None, saveplot=False, I0_same=False, time=None, percent_increase=None, waverange=[], setscale=None, cmap='jet', direc=''):        
    data = import_data(light_name, [distance], extrapad=0.15)[0]

    if time is not None:
        data *= time/1000
    if percent_increase is not None:
        data += data*(percent_increase/100)
    
    xx = yy = pix2mm(np.arange(0, data[0].shape[0], 1))

    fig, ax = plt.subplots(1, 1, figsize=(3.5,3.5))

    if setscale is not None:
        ax.set_xlim([0, setscale])
        ax.set_ylim([0, setscale])
        ax.set_aspect('equal')
        centerindex = round((len(xx) - 1)/2)
        xx += setscale/2 - xx[centerindex]
    else:
        ax.set_aspect('equal')

    plt.tick_params(which="both", bottom=True, left=True, labelbottom=True, labelleft=True)
    ax.set_xticks([0,2,4,6,8,10,12,14])
    ax.set_xticks([1,3,5,7,9,11,13], minor=True)
    ax.set_yticks([2,4,6,8,10,12,14])
    ax.set_yticks([1,3,5,7,9,11,13], minor=True)

    if not I0_same:
        I0 = np.ceil(np.max(data[~np.isnan(data)])/100)*100
    else:
        I0=I0_same

    tmpdata = data
    tmpdata[tmpdata < 0.1] = np.nan
    tmpdata[tmpdata > I0] = np.nan
    thisplot = ax.pcolor(xx, yy, tmpdata, vmin=0, vmax=I0, cmap=cmap, rasterized=True)
    #ax.annotate(f'{distance} mm', xy=(0.025, 0.89), xycoords='axes fraction', color='k', fontsize=18)

    if (waverange):
        ax.annotate(f'{waverange[0]}nm - {waverange[1]}nm', xy=(0.025, 0.025), xycoords='axes fraction', color='k', fontsize=12)
    
    divider = make_axes_locatable(ax)
    cax = divider.append_axes('right', size='5%', pad=0.0)
    cb = fig.colorbar(thisplot, cax=cax, orientation='vertical')
    if time is not None:
        cb.set_label(r'Exposure (J/cm$^{\mathregular{2}}$)', fontsize=18)
    else:
        cb.set_label(r'Irradiance (mW/cm$^{\mathregular{2}}$)', fontsize=18)
    #sclbar_len = np.round(0.2*xx[-1]/2)*2 # 2% of x length; round to nearest 2
    sclbar_len = 6
    #ax.plot([0.4*xx[0], 0.4*xx[0]+sclbar_len], [1.0*xx[-1], 1.0*xx[-1]], color='k', linewidth=2)
    #ax.plot([3, 3+sclbar_len], [1.0*xx[-1], 1.0*xx[-1]], color='k', linewidth=2)
    #ax.annotate(f'{int(sclbar_len)} mm', xy=(0.01*xx[-1]+sclbar_len, 0.025*xx[-1]), xycoords='data', color='k', fontsize=16)    
    #ax.annotate(f'{int(sclbar_len)} mm', xy=(0.1*xx[-1]+sclbar_len, 0.025*xx[-1]), xycoords='data', color='k', fontsize=16)    
    
    if label is not None:
        ax.set_title(label, fontsize=12)
    else:
        ax.set_title(light_name, fontsize=12)
    
    cb.set_ticklabels([int(num) for num in cb.get_ticks()])

    #plt.tight_layout()
    plt.subplots_adjust(wspace=0)
    
    if saveplot:
        #fig.savefig(direc+light_name+'.tiff', bbox_inches="tight", dpi=600)
        fig.savefig(direc+"outputs/beamprofile/"+label+'.jpg', bbox_inches="tight", dpi=600)
    plt.close()
    return None