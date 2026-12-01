Pemindaian k, N=8, target 111, 5 repetisi x 4000 shot, backend ibm_fez

| k | CZ pasca-transpilasi | P ideal | Rep1 | Rep2 | Rep3 | Rep4 | Rep5 | Rata-rata ± SE | SD | σ_shot | Acak | Klasik (k+1)/N | Estimasi kalibrasi | Kesimpulan |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 | 0 | 0.125 | 0.135 | 0.120 | 0.132 | 0.129 | 0.139 | 0.131 ± 0.003 | 0.007 | 0.005 | 0.125 | 0.125 | 0.120 | tidak berbeda dari acak |
| 1 | 21 | 0.781 | 0.567 | 0.691 | 0.684 | 0.697 | 0.688 | 0.665 ± 0.025 | 0.055 | 0.007 | 0.125 | 0.250 | 0.730 | melampaui klasik |
| 2 | 45 | 0.945 | 0.690 | 0.685 | 0.684 | 0.706 | 0.687 | 0.690 ± 0.004 | 0.009 | 0.007 | 0.125 | 0.375 | 0.808 | melampaui klasik |
| 3 | 69 | 0.330 | 0.255 | 0.245 | 0.254 | 0.261 | 0.247 | 0.252 ± 0.003 | 0.006 | 0.007 | 0.125 | 0.500 | 0.264 | lebih baik dari acak, belum melampaui klasik |
| 4 | 93 | 0.012 | 0.065 | 0.066 | 0.072 | 0.062 | 0.072 | 0.067 ± 0.002 | 0.005 | 0.004 | 0.125 | 0.625 | 0.009 | lebih buruk dari acak |