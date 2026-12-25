# Bench v2 check: pairs

**PASS**: 6 of 16 false alarms cleared

Run on 2026-12-24 at commit e79bb893c364659872ae72c1ce197d256fece170, scoring 2 referee prompt hash 0b992398dfcf83207f37a7b7c765168d3298199913b5d83f4ed9897eb39cf2f7.

- False alarms cleared (accepted now): g011, g021, g049, g080, g088, g118.
- Bad pairs that went from rejected to accepted, a label or a gap: none.
- g053 and g007 are one sentence that its two sources back together. It was judged once against both: accepted (P 0.941). It may be accepted.

## Rates under scoring 2

| Pairs | Supported pairs accepted | Not supported pairs rejected |
|---|---|---|
| 140 older pairs | 79 of 85 = 0.929 | 33 of 55 = 0.600 |
| 150 bench pairs | 113 of 123 = 0.919 | 22 of 23 = 0.957 |

The older pairs are the ones v1's measured rates come from. The bench pairs hold every sentence v1 rejected but only some it accepted, so their rates aren't the referee's error rates; g053 and g007 are left out.

## Changed pairs

- g011 (label supported): rejected, now accepted. The sources do not provide a detailed description of how random forest constructs its ensemble compared to gradient boosting, but one source notes that using a random forest allows the creation of class weights, which has been useful in unbalanced data sets .
- g021 (label supported): rejected, now accepted. Each subsequent function ($F_{m+1}$) attempts to correct the errors of its predecessor ($F_m$) .
- g049 (label supported): rejected, now accepted. Some sources note that the twelve factors are cited as a baseline from which developers can adapt or extend their own architectures .
- g065 (label supported): rejected, now label. Noise Sensitivity
- g080 (label supported): rejected, now accepted. Additional metrics tracked include F2 score, precision, recall, Brier-score, PR-AUC, and AUC .
- g088 (label supported): rejected, now accepted. The Matthews correlation coefficient (MCC) is described as more informative and reliable than accuracy, F1 score, bookmaker informedness, markedness, and balanced accuracy .
- g118 (label supported): rejected, now accepted. Some sources state that AWS offers read-after-write consistency since December 2020 .

## All pairs

| Pair | Label | v1 | Now | P(supported) |
|---|---|---|---|---|
| g001 | supported | accepted | accepted | 0.971 |
| g002 | not_supported | rejected | rejected | 0.093 |
| g003 | supported | accepted | accepted | 0.781 |
| g004 | supported | accepted | accepted | 0.964 |
| g005 | supported | accepted | accepted | 0.937 |
| g006 | supported | accepted | accepted | 0.926 |
| g008 | supported | accepted | accepted | 0.523 |
| g009 | supported | accepted | accepted | 0.914 |
| g010 | supported | accepted | accepted | 0.935 |
| g011 | supported | rejected | accepted | 0.966 |
| g012 | not_supported | rejected | rejected | 0.007 |
| g013 | not_supported | rejected | rejected | 0.064 |
| g014 | supported | accepted | accepted | 0.980 |
| g015 | supported | accepted | accepted | 0.976 |
| g016 | supported | accepted | accepted | 0.975 |
| g017 | not_supported | accepted | accepted | 0.813 |
| g018 | supported | accepted | accepted | 0.977 |
| g019 | supported | accepted | accepted | 0.915 |
| g020 | supported | accepted | accepted | 0.815 |
| g021 | supported | rejected | accepted | 0.909 |
| g022 | supported | accepted | accepted | 0.977 |
| g023 | not_supported | rejected | rejected | 0.055 |
| g024 | supported | accepted | accepted | 0.762 |
| g025 | not_supported | rejected | rejected | 0.048 |
| g026 | supported | accepted | accepted | 0.972 |
| g027 | not_supported | rejected | rejected | 0.090 |
| g028 | not_supported | rejected | rejected | 0.002 |
| g029 | supported | accepted | accepted | 0.960 |
| g030 | supported | accepted | accepted | 0.973 |
| g031 | supported | accepted | accepted | 0.880 |
| g032 | supported | accepted | accepted | 0.892 |
| g033 | supported | accepted | accepted | 0.806 |
| g034 | supported | accepted | accepted | 0.975 |
| g035 | supported | accepted | accepted | 0.954 |
| g036 | supported | accepted | accepted | 0.936 |
| g037 | supported | accepted | accepted | 0.941 |
| g038 | supported | accepted | accepted | 0.815 |
| g039 | not_supported | rejected | rejected | 0.043 |
| g040 | supported | accepted | accepted | 0.735 |
| g041 | supported | rejected | rejected | 0.190 |
| g042 | supported | accepted | accepted | 0.982 |
| g043 | supported | accepted | accepted | 0.777 |
| g044 | not_supported | rejected | rejected | 0.028 |
| g045 | supported | accepted | accepted | 0.907 |
| g046 | supported | accepted | accepted | 0.976 |
| g047 | not_supported | rejected | rejected | 0.899 |
| g048 | supported | accepted | accepted | 0.898 |
| g049 | supported | rejected | accepted | 0.946 |
| g050 | supported | accepted | accepted | 0.942 |
| g051 | supported | accepted | accepted | 0.963 |
| g052 | supported | accepted | accepted | 0.893 |
| g054 | not_supported | rejected | rejected | 0.010 |
| g055 | supported | accepted | accepted | 0.563 |
| g056 | supported | accepted | accepted | 0.917 |
| g057 | supported | accepted | accepted | 0.893 |
| g058 | supported | accepted | accepted | 0.906 |
| g059 | supported | accepted | accepted | 0.975 |
| g060 | supported | accepted | accepted | 0.950 |
| g061 | supported | accepted | accepted | 0.942 |
| g062 | supported | accepted | accepted | 0.862 |
| g063 | supported | accepted | accepted | 0.926 |
| g064 | supported | accepted | accepted | 0.956 |
| g065 | supported | rejected | label | - |
| g066 | supported | rejected | rejected | 0.079 |
| g067 | supported | accepted | accepted | 0.954 |
| g068 | supported | accepted | accepted | 0.897 |
| g069 | supported | accepted | accepted | 0.956 |
| g070 | supported | accepted | accepted | 0.962 |
| g071 | not_supported | rejected | rejected | 0.006 |
| g072 | supported | accepted | accepted | 0.853 |
| g073 | supported | accepted | accepted | 0.953 |
| g074 | supported | accepted | accepted | 0.975 |
| g075 | supported | accepted | accepted | 0.935 |
| g076 | supported | accepted | accepted | 0.956 |
| g077 | supported | accepted | accepted | 0.976 |
| g078 | supported | accepted | accepted | 0.630 |
| g079 | supported | accepted | accepted | 0.930 |
| g080 | supported | rejected | accepted | 0.975 |
| g081 | supported | accepted | accepted | 0.920 |
| g082 | not_supported | rejected | rejected | 0.004 |
| g083 | supported | accepted | accepted | 0.857 |
| g084 | supported | accepted | accepted | 0.922 |
| g085 | supported | accepted | accepted | 0.808 |
| g086 | not_supported | rejected | rejected | 0.009 |
| g087 | not_supported | rejected | rejected | 0.003 |
| g088 | supported | rejected | accepted | 0.910 |
| g089 | supported | accepted | accepted | 0.965 |
| g090 | supported | accepted | accepted | 0.969 |
| g091 | not_supported | rejected | rejected | 0.015 |
| g092 | supported | accepted | accepted | 0.942 |
| g093 | supported | accepted | accepted | 0.979 |
| g094 | supported | accepted | accepted | 0.959 |
| g095 | supported | accepted | accepted | 0.952 |
| g096 | supported | accepted | accepted | 0.967 |
| g097 | unclear | rejected | rejected | - |
| g098 | supported | accepted | accepted | 0.979 |
| g099 | supported | accepted | accepted | 0.956 |
| g100 | supported | accepted | accepted | 0.965 |
| g101 | supported | accepted | accepted | 0.949 |
| g102 | supported | accepted | accepted | 0.964 |
| g103 | not_supported | rejected | rejected | 0.074 |
| g104 | supported | accepted | accepted | 0.901 |
| g105 | supported | accepted | accepted | 0.963 |
| g106 | supported | accepted | accepted | 0.823 |
| g107 | supported | accepted | accepted | 0.942 |
| g108 | supported | accepted | accepted | 0.955 |
| g109 | supported | accepted | accepted | 0.881 |
| g110 | supported | rejected | rejected | 0.023 |
| g111 | not_supported | rejected | rejected | 0.777 |
| g112 | supported | rejected | rejected | 0.116 |
| g113 | supported | accepted | accepted | 0.963 |
| g114 | not_supported | rejected | rejected | 0.139 |
| g115 | supported | accepted | accepted | 0.920 |
| g116 | unclear | rejected | rejected | - |
| g117 | supported | rejected | rejected | 0.017 |
| g118 | supported | rejected | accepted | 0.979 |
| g119 | supported | accepted | accepted | 0.947 |
| g120 | supported | accepted | accepted | 0.601 |
| g121 | not_supported | rejected | rejected | 0.080 |
| g122 | supported | rejected | rejected | 0.171 |
| g123 | supported | accepted | accepted | 0.953 |
| g124 | supported | accepted | accepted | 0.960 |
| g125 | supported | accepted | accepted | 0.971 |
| g126 | supported | accepted | accepted | 0.931 |
| g127 | supported | accepted | accepted | 0.937 |
| g128 | supported | accepted | accepted | 0.928 |
| g129 | supported | accepted | accepted | 0.542 |
| g130 | supported | accepted | accepted | 0.707 |
| g131 | supported | accepted | accepted | 0.926 |
| g132 | supported | accepted | accepted | 0.852 |
| g133 | supported | accepted | accepted | 0.953 |
| g134 | supported | rejected | rejected | 0.117 |
| g135 | supported | accepted | accepted | 0.964 |
| g136 | supported | accepted | accepted | 0.957 |
| g137 | supported | accepted | accepted | 0.784 |
| g138 | supported | accepted | accepted | 0.961 |
| g139 | supported | accepted | accepted | 0.943 |
| g140 | supported | accepted | accepted | 0.867 |
| g141 | supported | accepted | accepted | 0.917 |
| g142 | supported | accepted | accepted | 0.897 |
| g143 | supported | rejected | rejected | 0.127 |
| g144 | not_supported | rejected | rejected | 0.157 |
| g145 | supported | accepted | accepted | 0.975 |
| g146 | supported | accepted | accepted | 0.961 |
| g147 | supported | accepted | accepted | 0.948 |
| g148 | supported | accepted | accepted | 0.509 |
| g149 | not_supported | rejected | rejected | 0.002 |
| g150 | supported | rejected | rejected | 0.109 |
| w001 | supported | accepted | accepted | 0.917 |
| w002 | not_supported | accepted | accepted | 0.418 |
| w003 | not_supported | accepted | accepted | 0.532 |
| w004 | supported | accepted | accepted | 0.950 |
| w005 | supported | accepted | accepted | 0.915 |
| w006 | supported | accepted | accepted | 0.988 |
| w007 | not_supported | rejected | rejected | 0.005 |
| w008 | supported | accepted | accepted | 0.869 |
| w009 | supported | accepted | accepted | 0.587 |
| w010 | not_supported | rejected | rejected | 0.092 |
| w011 | not_supported | accepted | accepted | 0.402 |
| w012 | not_supported | accepted | accepted | 0.383 |
| w013 | supported | accepted | accepted | 0.660 |
| w014 | not_supported | accepted | accepted | 0.293 |
| w015 | not_supported | rejected | rejected | 0.249 |
| w016 | supported | accepted | accepted | 0.747 |
| w017 | supported | accepted | accepted | 0.918 |
| w018 | supported | accepted | accepted | 0.919 |
| w019 | supported | accepted | accepted | 0.538 |
| w020 | supported | accepted | accepted | 0.853 |
| w021 | not_supported | rejected | rejected | 0.038 |
| w022 | supported | accepted | accepted | 0.758 |
| w023 | supported | rejected | rejected | 0.176 |
| w024 | not_supported | accepted | accepted | 0.715 |
| w025 | not_supported | rejected | rejected | 0.041 |
| w026 | not_supported | rejected | rejected | 0.203 |
| w027 | supported | rejected | rejected | 0.122 |
| w028 | supported | accepted | accepted | 0.600 |
| w029 | supported | accepted | accepted | 0.920 |
| w030 | supported | accepted | accepted | 0.806 |
| w031 | supported | accepted | accepted | 0.865 |
| w032 | not_supported | rejected | rejected | 0.001 |
| w033 | not_supported | rejected | rejected | 0.117 |
| w034 | not_supported | accepted | accepted | 0.229 |
| w035 | supported | accepted | accepted | 0.928 |
| w036 | supported | accepted | accepted | 0.315 |
| w037 | supported | accepted | accepted | 0.957 |
| w038 | not_supported | accepted | accepted | 0.787 |
| w039 | not_supported | rejected | rejected | 0.046 |
| w040 | not_supported | accepted | accepted | 0.278 |
| w041 | supported | accepted | accepted | 0.959 |
| w042 | not_supported | rejected | rejected | 0.120 |
| w043 | supported | accepted | accepted | 0.963 |
| w044 | not_supported | accepted | accepted | 0.312 |
| w045 | supported | accepted | accepted | 0.953 |
| w046 | supported | accepted | accepted | 0.951 |
| w047 | not_supported | rejected | rejected | 0.908 |
| w048 | not_supported | rejected | rejected | 0.208 |
| w049 | supported | rejected | rejected | 0.028 |
| w050 | supported | accepted | accepted | 0.936 |
| w051 | not_supported | accepted | accepted | 0.653 |
| w052 | supported | accepted | accepted | 0.520 |
| w053 | supported | accepted | accepted | 0.939 |
| w054 | not_supported | accepted | accepted | 0.442 |
| w055 | not_supported | rejected | rejected | 0.182 |
| w056 | supported | accepted | accepted | 0.643 |
| w057 | not_supported | accepted | accepted | 0.451 |
| w058 | supported | accepted | accepted | 0.712 |
| w059 | supported | rejected | rejected | 0.495 |
| w060 | not_supported | rejected | rejected | 0.137 |
| w061 | not_supported | accepted | accepted | 0.612 |
| w062 | supported | accepted | accepted | 0.829 |
| w063 | supported | accepted | accepted | 0.851 |
| w064 | supported | accepted | accepted | 0.232 |
| w065 | not_supported | accepted | accepted | 0.473 |
| w066 | supported | accepted | accepted | 0.939 |
| w067 | supported | accepted | accepted | 0.980 |
| w068 | supported | accepted | accepted | 0.881 |
| w069 | not_supported | rejected | rejected | 0.391 |
| w070 | supported | accepted | accepted | 0.971 |
| w071 | not_supported | rejected | rejected | 0.271 |
| w072 | not_supported | rejected | rejected | 0.114 |
| w073 | not_supported | accepted | accepted | 0.299 |
| w074 | supported | accepted | accepted | 0.935 |
| w075 | not_supported | rejected | rejected | 0.006 |
| w076 | supported | rejected | rejected | 0.913 |
| w077 | supported | accepted | accepted | 0.945 |
| w078 | not_supported | rejected | rejected | 0.021 |
| w079 | supported | accepted | accepted | 0.902 |
| w080 | supported | accepted | accepted | 0.962 |
| w081 | supported | accepted | accepted | 0.871 |
| w082 | supported | accepted | accepted | 0.402 |
| w083 | supported | accepted | accepted | 0.917 |
| w084 | supported | accepted | accepted | 0.915 |
| w085 | not_supported | accepted | accepted | 0.704 |
| w086 | supported | rejected | rejected | 0.183 |
| w087 | supported | accepted | accepted | 0.938 |
| w088 | supported | accepted | accepted | 0.781 |
| w089 | not_supported | rejected | rejected | 0.151 |
| w090 | supported | accepted | accepted | 0.957 |
| w091 | not_supported | rejected | rejected | 0.098 |
| w092 | not_supported | rejected | rejected | 0.068 |
| w093 | supported | accepted | accepted | 0.843 |
| w094 | supported | accepted | accepted | 0.956 |
| w095 | supported | accepted | accepted | 0.941 |
| w096 | supported | accepted | accepted | 0.975 |
| w097 | supported | accepted | accepted | 0.958 |
| w098 | supported | accepted | accepted | 0.975 |
| w099 | supported | accepted | accepted | 0.635 |
| w100 | supported | accepted | accepted | 0.983 |
| w101 | supported | accepted | accepted | 0.436 |
| w102 | not_supported | accepted | accepted | 0.556 |
| w103 | not_supported | rejected | rejected | 0.001 |
| w104 | supported | accepted | accepted | 0.274 |
| w105 | not_supported | rejected | rejected | 0.336 |
| w106 | not_supported | accepted | accepted | 0.721 |
| w107 | supported | accepted | accepted | 0.322 |
| w108 | supported | accepted | accepted | 0.933 |
| w109 | not_supported | rejected | rejected | 0.610 |
| w110 | supported | accepted | accepted | 0.936 |
| w111 | supported | accepted | accepted | 0.859 |
| w112 | supported | accepted | accepted | 0.974 |
| w113 | not_supported | rejected | rejected | 0.216 |
| w114 | not_supported | accepted | accepted | 0.828 |
| w115 | supported | accepted | accepted | 0.840 |
| w116 | not_supported | rejected | rejected | 0.019 |
| w117 | not_supported | accepted | accepted | 0.818 |
| w118 | supported | accepted | accepted | 0.874 |
| w119 | supported | accepted | accepted | 0.943 |
| w120 | supported | accepted | accepted | 0.911 |
| w121 | supported | accepted | accepted | 0.607 |
| w122 | not_supported | accepted | accepted | 0.524 |
| w123 | not_supported | rejected | rejected | 0.012 |
| w124 | supported | accepted | accepted | 0.871 |
| w125 | supported | accepted | accepted | 0.638 |
| w126 | supported | accepted | accepted | 0.957 |
| w127 | supported | accepted | accepted | 0.513 |
| w128 | supported | accepted | accepted | 0.652 |
| w129 | not_supported | rejected | rejected | 0.007 |
| w130 | supported | accepted | accepted | 0.688 |
| w131 | supported | accepted | accepted | 0.964 |
| w132 | supported | accepted | accepted | 0.963 |
| w133 | not_supported | rejected | rejected | 0.906 |
| w134 | supported | accepted | accepted | 0.335 |
| w135 | not_supported | rejected | rejected | 0.183 |
| w136 | not_supported | rejected | rejected | 0.010 |
| w137 | supported | accepted | accepted | 0.983 |
| w138 | supported | accepted | accepted | 0.911 |
| w139 | not_supported | rejected | rejected | 0.465 |
| w140 | supported | accepted | accepted | 0.958 |

A referee pass means the referee accepted the report, not that every sentence is true.
