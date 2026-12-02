'''
The "physical condition ANSWER" toy model, whatever.

因為各種原因, 我被建議應該自己製作一個**乾淨**的模型
同時，如果需要考慮到天空座標的話, 這只能算是一個暫時性的工作
不過就暫時先這樣吧
'''

# ---------------------- Import Module ---------------------- #
import numpy as np
from matplotlib import pyplot as plt

# -------------------- Basical Variables -------------------- #
projectRoot = '/Users/aqing/Documents/1004/line-modeling_Circinus' # feifei
toyPath = f'{projectRoot}/data/sim_model_toy'

# --------------------- Manual Setting ---------------------- #
mode = 'resolved' # ['resolve', '165hco+']
model_item = ['Tk', 'nH2', 'Nco', 'Phib'
              #'Xhco+',
              ]

# Set physical condition range & figure feature
phy_info = {
    "Tk":    {'model range': (np.log10(30), np.log10(300)), # 外圍30 K，中心300 K
              'title': 'Kinetic Temperature (K)',
              'fig range': (0, 350), # leaner scale
              'cmap': 'hot',
              },
    "nH2":   {'model range': (np.log10(300), np.log10(3e4)),
              'title': r'Number Density (cm$^{-3}$)',
              'fig range': (5e2, 3e4),
              'cmap': 'inferno',
              },
    "Nco":   {'model range': (np.log10(1e18), np.log10(5e19)),
              'title': r'CO Column Density (cm$^{-2}$)',
              'fig range': (1e18, 5e19),
              'cmap': 'inferno',
              },
    "Xhco+": {'model range': (np.log10(5e-9), np.log10(9e-9)),
              'title': r'$X_{hco^+}$ Abundance',
              'fig range': (5e-9, 9e-9),
              'cmap': 'jet',
              },
    "Phib":  {'model range': (np.log10(0.3), np.log10(0.9)),
              'title': 'Beam Filling Factor',
              'fig range': (0.5, 1),
              'cmap': 'gray',
              },
    }

# Gaussian filter parameters
sigma = 50 # unit: pix, the 'width' of the Gaussian distribution

# Spiral filter parameters: r = a * exp(b * theta)
narm = 2 # number of spiral arm
pitch = np.deg2rad(20) # 傾角
b = np.arctan(pitch) # tan(pitch) = b
a = 10 # 痾就是當 r = a 時, thata = 0, 總之就是控制整個圖形的平面旋轉...隨便設一個
arm_width = 30 # unit: pix

# ---------------------- Auto Setting ----------------------- #
# data_shape
if mode =='resolved':
    regridPath = f'{projectRoot}/data/regrid_map_resolved'
    data_shape = np.load(f'{regridPath}/mom0_co-21_smooth0.41as_3.0sigma_regrid.npy').shape
elif mode == '165hco+':
    regridPath = f'{projectRoot}/data/regrid_map_with-hco+'
    data_shape = np.load(f'{regridPath}/mom0_co-10_smooth1.65as_5.0sigma_regrid.npy').shape

data_shape = (200, 200)

# pixel coordinate
ny, nx = data_shape[0], data_shape[1] # order not sure QQ
y0, x0 = ny / 2, nx / 2 # central pixel
y, x = np.mgrid[0:ny, 0:nx] # x,y coordinate grid

# -------------------- Gaussian Filter ---------------------- #
Gaussian = np.exp(-((x-x0)**2 + (y-y0)**2) / (2 * sigma**2))

def Gmodel(G, edge, center): # edge & center are in LOG SCALE! (log10)
    return 10 ** (edge + (center - edge) * G)

if data_shape == Gaussian.shape:print('The Gaussian filter is done.')

# put physical condition range on Gaussian filter
for mitem in model_item:
    e = phy_info[mitem]["model range"][0]
    c = phy_info[mitem]["model range"][1]
    phy_info[mitem]["Gaussian model"] = Gmodel(Gaussian, e, c)

# --------------------- Spiral Filter ----------------------- #
dy, dx = x - x0, y - y0 # 每個點相對中心的 x, y 位移

# 極座標成員 (r, θ)
r = np.sqrt(dy**2 + dx**2) + 1e-6 # 每個點到中心的距離, 加一點餘量避免為零
theta = np.arctan2(dy, dx) # tan = y/x, 以畫面中心為參考點所以用的 dy, dx

# r = a * exp(b * theta)
arm_theta = (1/b) * np.log(r/a) # 反寫方程式, 代表極座標下，應該出現圖樣(arm)的角度
dtheta = theta - arm_theta # 每個像素(theta)與應該出現 arm 之處的角度差
delta = (dtheta + np.pi/narm) % (2 * np.pi/narm) - np.pi/narm # 法克不知道這是三小啊

dr = r * delta * np.cos(pitch) # 每個pix 與 arm  的直線距離
'''
媽的看不懂啊
'''
arm = np.exp(-dr**2 / (2 * arm_width**2))
dimmer = np.exp(-r**2 / (2 * 100**2)) # 漸暗
Spiral = arm * dimmer

def Smodel(G, edge, center): # just AS Gmodle
    return 10 ** (edge + (center - edge) * G)

# put physical condition range on Spiral filter
for mitem in model_item:
    e = phy_info[mitem]["model range"][0]
    c = phy_info[mitem]["model range"][1]
    phy_info[mitem]["Spiral model"] = Gmodel(Spiral, e, c)

# --------------------- Save Model Data --------------------- #
Ganswer = np.stack([phy_info[m]["Gaussian model"] for m in model_item], axis=-1)
Sanswer = np.stack([phy_info[m]["Spiral model"] for m in model_item], axis=-1)

np.save(f'{toyPath}/sim_toyModel_Gaussian.npy', Ganswer)
np.save(f'{toyPath}/sim_toyModel_Spiral.npy', Sanswer)
print('Toy models are saved.')

# ------------------------- Figures ------------------------- #
# Gaussian model figure
plt.figure(0)
# figure from `fit_resultMap_pix.py`
if len(model_item)==4:
    fig, ax = plt.subplots(2, 2, figsize=(10, 7)) # 存下來就好看了
elif len(model_item)==5:
    fig, ax = plt.subplots(3, 2, figsize=(14, 7))
else:
    print('May not show Gaussian model by mpl, but data is saved.')
    # 不進行以下動作怎麼寫????

ax_flat = ax.flatten() # 壓成 1d 這樣可以用洄圈
for i, mitem in enumerate(model_item):
    splot = ax_flat[i].imshow(phy_info[mitem]["Gaussian model"], 
                              vmax=phy_info[mitem]["fig range"][1],
                              origin='lower', cmap=phy_info[mitem]["cmap"])
    cbar = fig.colorbar(splot, ax=ax_flat[i], fraction=0.046, pad=0.04) # 神奇小數值
    ax_flat[i].set_title(phy_info[mitem]["title"])

# Spiral model figure
plt.figure(1)
if len(model_item)==4:
    fig, ax = plt.subplots(2, 2, figsize=(10, 7)) # 存下來就好看了
elif len(model_item)==5:
    fig, ax = plt.subplots(3, 2, figsize=(14, 7))
else:
    print('May not show Gaussian model by mpl, but data is saved.')

ax_flat = ax.flatten() # 壓成 1d 這樣可以用洄圈
for i, mitem in enumerate(model_item):
    splot = ax_flat[i].imshow(phy_info[mitem]["Spiral model"], 
                              vmax=phy_info[mitem]["fig range"][1],
                              origin='lower', cmap=phy_info[mitem]["cmap"])
    cbar = fig.colorbar(splot, ax=ax_flat[i], fraction=0.046, pad=0.04) # 神奇小數值
    ax_flat[i].set_title(phy_info[mitem]["title"])
plt.show()