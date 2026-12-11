import numpy as np
import numpy.typing as npt

string = "rgbrgbrgbr"

trad_dic = {
    "r" : 2,
    "g" : 3,
    "b" : 5
    }

signal = np.array([trad_dic[letter] for letter in string], dtype=float)
signal -= np.mean(signal)

print(signal)

 
print(np.fft.fft(signal) )

np.fft.fft(signal)
n = signal.size
timestep = 1
freq = np.fft.fftfreq(n, d=timestep)
print(freq)