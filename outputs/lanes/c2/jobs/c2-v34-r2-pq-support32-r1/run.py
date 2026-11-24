import base64,json,zlib
FILES=json.loads(zlib.decompress(base64.b64decode('eJytfQt32ziS7l/RzpwzkhLGzffD0+pzs+n03tybSTKd9OzuVfvoKBYdq6OHI8lOMtnsb79fASAFEhBZ8NrpTiyR/AigUIUqoB7f/rTb3m4Ws8Pn7Wy/vd1dlrP5bj1bl4fd8vLscn/3p/PBn/aX25vSU5eXCw93ePIObzO7m++W881hj1/L1fLD8v2q9C6365tVeSi9u/nqtvx99/vm5+f/mP3y4l0UeoGfJ2Eaei+e/jx78/Lpvz5/+Xb2j7fvnv9t9vb1qxfPZp/9xPe9m09ehj/vdrell50FaRjmeRHlYVzkaQfeq99evmyh+QZaGPpZmPtJmmVBHMSJG16YGK1LkigL0Lo4CovUsXmWziZZlCd5EYeRH0exG1xmtM4HjB/mRVoUvl+4dTZoD156lid+FCZ5koIeRZExaCtgH4QaVkQLPYIwCNDEosiTKAldAU2K+LmfBVmRhVGcopGugG2apGdFiqkc+JmfRHEeu7bQRpUwy/00itIkKoKoDYifME2cOC4PkiDIwjAswjDIiw5AFssVYJAo9PMUtE5jYxb24JkkLoLCD4vIj4qkiKPcDc7W2zwNsiTOwzSI2nO6B83kuLRIsjzLfMisrIjb8qAbzqBtdoZ57GPeYQomEYu0PQznQAsmwxWh78dBlmIAk7gIXAFt9AjiGD1O4ijxi8gV0CQJsNDTMAgTNNB5EC1ESYM0gzSI0ToIQmMM8zhzWuLyMz8IIZ/9DEK1SBNjDDVABsMRXIwlKaEBRFONOdgN16YwwflxHPgF+hpHJoW74WydzdMoAOuCJK6NM4lb5AFWohQLJvgtN4jbCWchbRHHmCRpmKdpGqeG6LOQtpPhXGjB4jcCjPIIykFC0i8z2KMP0EaPrIiKPAYbx2HRXuB6AS0kAR5GMMyjAhziOoZWokRBkWcxlA5oCy28EKt8mDqtbyE1Ls2ACh5OwzYD64isBS71I2gvkZ/lkZ8HviOeKVITP8999BUMkkRp6ohn6W8UBCn4N0Azk7A9ZXrgLEol9KGoiP0giFLITic4i/pSgENSsQJDiWkzsI26PUucAzWYSxzUNMjmBPpV6KdFV4eZS1yApuGZCICgb1ui9gLa9HwILcjpIkhhQLSVmD5Am06ZhnGWBGGYhXFothBKSRw7LXGQ0nGYBJh+ZIsYTKwBspa4kPS1KEYDAwguo8PdcKZQhZlEUjDLijRO0rYM7IGzdTZHN6F3RDnML4PhuuHa1AUc5kla4LEixEQ0WKQTzqAtBD7U+ijJsDKBxpExnS207Vnj+MRgrnEAS5I8sy/CvXgmPUJa2tIU9owfZr5zj20UgRFSkCESYFq79thCE6hYaBsMr9g2AcG/RZC78ZsP4YyJgymIdbg9Z3RAFr9BtEBbw/IR+GlmrJg9cCaBoeKTneRD3cpDwwbugbN1NgNMDlYr8tRQAnvgTOqirwmpL3meJaas6oaz8Rs6mYF5aVvHsBZspO1hNz4tmOxGJhDplJCCGSavK6CNHrGPpQ0Ewb9+W/71AlooIrQ/WMBQppPMtcs2miRBlhfoNZQsGDctwDiKYKK48VtUQFdDv4OUdp46AHn8hvkcZAF4lzYX3dAsBC5SKH9+lAMzNBaQHjhLX7FwgNtyyOY2KXqwbLxGyy7oBwsJdr8TnI2u6CLmcYLupnnSnso2uvYxG5cQXF4roPbFMILyKMgNY7oX0DrxioREQp6kxkrUi2cVfkUIayECaBi4jqCVJICKwqSAOLVMmATGWORkviXQSVPI+SKBTdMBx7Pd0jjMSRVCbwtDVeuBM02FlHauYN/mSRyDMG5wlq6SlQoqQHHBr8Zs6YYzzYSEBiCNIlLsQ2O3vRvOYpdD5AUJbC2svrFvsK6FsH2WG5sWTMMthdqXxZAtRQoTs4saTMMNVC38NA6CnGxzzlzuMdwwkaGSRgFU8tTcLu4DtNEEHU2TPKXDiiIzugxFJHRb2CBMIU2h5WIMfUN31gF5hlsBWwZICWm8uUHjbjiLpQDzOU8jP4mTODP5rRvO1tkMi5AP5arAQukIZ8rSEKwGxS+OYlp2jenSCWeRpKGf0qpbQHGB2tJFCq7hxiYG13DLSHfG/PPzIjP0tF5AC0HQtCBJseZA2TB2O3sBLSSBdQXNvoC6kfuJsV72ANqIAmUjIzmdAtnUOMiUcDt9g8YBOyZNc4ylRUPQAHkH3ljJIzpAIi0rN6R0N5wpUkmtj2C6BZDVpGK54dl6i37mdLAMMhubxT1wpjzFRIZZCS08gRZobIR1w1mkqY+hKyBYwL20xcYgbt+BN5sazCUuEupVCguItty7Zgt3bxLzGJqun4R+YO7e9wJa9ibzDFYW+SFkQdBFEeYKB3MaaiRUStjTfmycyEMhiTKXvRKa0yGd0fhoSYKZ0wHI4rg4h+qXRymmIIajbW31wFl2nyOwWloEoQ8719iK7YGzdRbcFmeYMQGmTlui9sCZ1A0z4o4kAiH93Ng76IazEDeEdhpFcZKSk4mxD2ajbQ/D8YnBPQyIoB+ARUi1zA3+6AW0zj4IrZgEDXnXuAJaSJIHAdbNKIVabvrU9AHaiAIRk9ApOlR9c/clSWi704HhUqjRWQaNIyjyAG3tAmQwXHoGnc2HGoOZiPYZBz49cG0Kp2Q1JNB3Uz8NYzTUDc7W2SKD9uxHPgnottbWA2e6D8V0qgDlPoCaD4vfCc5y0BMmmHfkw0b2pTmdLbTtZDgXYrAYDuTAXC5InYRcCAwFqxfQQhBwR5YG6G5EZ96ugCZJIPwiOo+nVdjiENKHaKFKkAEojU/0GcIHC4LbEhcnEdRoKJWY0oYlrAOyljioHEGSkaYv9hLc4CxKDLlKpVjcoPtCcLnB2TpLQwf1FBMxMYzqHjhTnkLFSjMyp4njjC22bjibNE2g3UPfhUpZoJ0M2vYscXxicHVKYg+fNtqh6Bvn3b2AFoJATyuIvND3DIe9XjzLCpcWRZDF5CWRYyFuM1wfoo0osPZD2nhK89hQO9K4SAM3Iy4jFx3oqbRRHhpHSDogb5dSuO9GwgXBFKo9cCaBsYIUUKGh4qcksdzgbJ2lbayiiLC8QbdwbJ7NhzKEuMrTACycGMcV3XA2d70soqmMJQ6oHNr2bVOyicHkt0zsbtAJCBbjtoLfi2ehRwgGgLWQhj663TV+TH6DJhkUfi62tJPO+cL1oMx9cpH1YVuHUKbbgAkgfaddSp9MNwiZIEzDyDgB1gF5HpSQfOJMhTyrjWOfHjiLz14S0s5YksV+4No4W1+h2kdhBj0/NrwtetAsrgx+HGGehMRtvrkcdcLZTnsg+WDwY31L4jzjULbPgZJNCq4DZVzAUIWoB2+YsqoPz0KODJpaFARZCvlnbOn0AlopksYwpskV1dgw6cOzHsBBnKZC2EPkGw1MKWDCTZmELZMLf2pY/oEhDjRA3n4JFt0sodO8GGLVoHA3nE2ZjOhcH2BxbjGoe/BsvfWhMUcFFEDf3KHsgbNpk+SuADGVxJYzgW44iyQNyM3Rj0CM3HJAbSNu34YJmxpcbTIqaDWHJRNHWdY1W5jLG1aMKI1z6LoZ+Zm4AlpIQidleepD2w1TU5vsATyhTYJ1sSZFsFyNKQP5HbnsUCbkERxGwhxMIV4NqaoBMjguOSuwgBQBlkuShIbC0Y3WJnByltG4UfQbVErYW25wlr7GUDdguoEiRWEY0z1wbeImIC741ifH3Sw2N6+64QzSJuA3WuECzGif3LQZpO3kNwdasNgtgXYaQ8SkORbMMDSt1T5Akx5x6seQ8nGAFd04UenFMwlCzpjgN5gKmDeJ6whaSOLT0Rt0jpgOLQxzH3pm5uiqHOcF+aIHWM9jw8NEw+N5cgUhhQkFYe77ubGcd6PZXPV8UCMW1qUZH9qNZutpQsdRYVLQKuLWNoveEoMzwtT3ybupzWidYDaH2ADNhQJJvrSJoUdaiNrnx8UlA9tnMkwjP1A+xY5wNkqkkFNBTsG1hjtiH5yNFBQtjY6icYWx59yDZ6NGmKYkQGnPxTz0gEjEKufmw+VD7qUZbWJnkREWpQOyVMiEFKoYCimdCRpb9j1wlgAcrDwwnmF0wNYyzid64CydDaCc+ZHYFU8NX+weOIu6AnPbFxFMYeA6djZlpSD3SzrdIXWZQ9seDZJPDKYGCTUqybBsBLStayzhvYAmQWIoF3iMtkj8woiv6gW0kCSi2Js896FHWqRyN56NJnGYU6xHRodQviEP0jSPM8f9kYKOd4KYPBqMJU3D422P4H4/j6EXo4mdzeNtj2QUCEVR9tBxDf27B87WV8goMjqCyHK62ANn9T1PCxgBfkQywQ3OZo2nKZYi0CIGNQxus1C2b3+ETQvu/ghgYFeRD5KfGvpZL6CNHqHY+orReCPWoxfPQhCayRTtBjGTGm5wfYDWYADoBnQoE9uOLPPAh0LopkFSUgsQIwxpW7ILkOczGUQxaQaxH1g63ANnc0GPaXGDapsH5gZTD5ytswnMtRAaOHQ1w0WvB86iukS0Kyz8AtLMsO674aybX7QtDG0eJoIpDGy07fOZZBODHREg9jHSGDPFOI3uxbPQIyV/zpSUvzwwTtt6AW0RAXQQSC5DeW4KhD5AG01ga0QiIhmGltHjJCsyl3hu8un0yaJM4hDLiBF7owOy2C0qoP9hPmM2k+OzG5xJXwr3gLiCrkshtcaE6YazdTYsCj/KsRTlRjB8D5qF28AVFOELTgNF3ODsdgKWD3IxCPLM8K61kbaH2/i0YHJbRI3zyVmSBKAzoIUecUJ+BkDzQ1O57wW0kiSlYMYCnOU7d9lGFBjlmINhQNlyDC9vfAMOdjLesKjFUGEyiufODWcSHZBlvMFABYUhVVNKo2XMwW44S0IaiCMKPMRUTEx7pgfO0lksHSTkAnBbbJi+PXCWZDRhik6GeCokvnOCsx2k+jAqo4IOfCnKhUHbHuONTwxufqAY4i8JKd2V6W7ai2ebfLACY9r7z/PQtBZ6EW0kiSnQJkoxowvDhboP0JofKIE2HhEY1vZ2nwu/8H1XB+U8CaFQksVv5iDTAXkHbmGYYRaKKGdzp64HzuIRi3lMpiX5Q2AVcYOzdZa2hjAHi6QoDH/nHjiLrxAFN8P89cWptBuc7bwNlE0LCtQvMLPb4t5G277zNjYxuA7KAQWxFAUYJMuMZFK9gJbztoTiHzKsO5HhjNMLZwnRSOMQhha5JifG8U4fno0isGaCIgiyCE+a/S2SwCm+lDR8ylUSkpFOQUcdgLwDgIIEVRZDM/Ut0qAbzhJiVe1awQDJjKPAHjhLZ+lkjHJNYvR8Qx/qgbOEV4V05I5hK8T+mhOcTXWhRZd2OrMAvNtefG207TsGYBODG/GG7/BQgSYW5nlgL6B19gW0dUqZqXJjg6gX0EaSMKbcEylZH0bMah+glSgwGhJ5zNg+mcFsosxVTqtbjEZD2lNCBtCkvR3bQOQdBmCpBH9goaTsHYUbnEWe0l5TFKU5JfFoHy/2wdl6C6kHUU++EJiIbnCW5S2JwWeUYgTiqm1x9cDZhGkCpCCmdCWUWY9B3L7DADYxuMsbJl5EscgxeXRGroA2goArxG4TTGs/dAW0kSRMIkpaDMUyb4uEXkArUVKKHIF+Dynd9hEAIFmMbgZcSIg+WD/Ii7bG1gBkMRw6CkpQbojAT9ouhH1wJoXzhLytYPhDwASW8euEs3WW0uWAEEVGYXRucCZ1cz+LhQMm+XO2V7geOAtt6eAd/EZpHsK28mIlbQ+/8WnB5DfYW1AMfMpEAD2wixpcA46CPGCzFoUwXV0BbRTxoeFjxlBKM2O7vRfRRhSIrIwC2CmHUdvnJaSzG0eXEp8WzAwrexFTgEEHIE+lhM4GZSOFPMgwFd3gLCc+FGtUZDHt87Y1yj40W1/9NE7jOBUhzm1q9MBZdp/jjPyTM59c89q7xT1wtlyiFOYBqqZ5RtOCQdo+jZJNC+75Wx7QRBah0VnQXo96Aa2Tj+yZIENDU4M9egFtJEnjgEx9SgTadvjrBbQdCPg+yRaKlYHdb7QwiaAQO/BbckYnyQUdyWP2GBHdDUCWv2REhmWciChsI0lVH5zpopf4URxkWUrZlMO2/3QfnNnZPI5iAVn4YF9jSnfDmdGMAYVvinzUaWQko+6Bs4UywtKik+RQ5NY0+MNC2x6HST4xmB6TFKsAKzOGmQkDhDP7ejwmsVoWWJT8AEQO2ilz+gFNkvjkLgl5FaRgYdcGWsNLQ5FCC12GKGwPYRiBGd0iAkJKCJzRiTy0LUOh1AFZCmUUUEwj1D/IwMIQMD1wNg90CkWhaDwgdnaXpVCGVG2BoguCnEx/NzhbMGMEhS2ifAJmNEUPnNX3PA7oNABrEa629VMbbXs0Sj4xuAEBAZg3Cin+GjZ/WyL0Ato2KMNIbClC0vjt+Kp+QJsFV/hBSo4I5FlscFwfopUqlM4H4oUCZ9qJ3NIi9n03/0myF0Bk6PpQ8ttSVcfjGXDk402x8JjOfluH6UGzWAxZLA5riwBGXDuauwfN0tMkxLJB/qwZxfc5odnOemBMByIPXtxOfdwNZjMTkpD8ETNSdo1QGRtR+2w3Lhm4plua+uTXLUIt2+7dvXjWSUdSj8qvwMqMHfEsxIjorMenjFymmdWHZ6EH1twop8D/gDy62keDBa0CLlGl6RnlMouymAKhMr8tBnQ8FpeFdFAmirnkftb2Ge9BsxQ6itA6cgNJic+cwCwdjQPo3WLHOYZq79ZTU1/JyEUKBgykJ6XhckGzaCvg/igqyDc0yYwAMhtVe9iMTQcmm5E3CR1y5yK3V0dvmflJ8pgSm2LmYfCKdkhfL55JjRS8gI7CpqR02x1Thak9UiZmygdEB1EyAc0vr5/99nZ2u1luNw9U4u0kIo/TLGXFXBBZZd5cAFmF3lwAWaXeHAB5xd566dzHeS50YXKfpeCbGySr5JsbJKvomxMkr+xbA5Jb+A0Kbb2XlZBiG1J6EDTH7Div9JsGCMMVNiYlCqesDLkroKK2Dkg6UuFHAe0uxiYf8qq/6V2GmkpbE9DMEz9zbmFmtDAMKayRao1FoUqm7wAYmGMY0jEwUMGDRRh3t7CLD+9Jli42bECCBVMqi4FVJo3cIW2kSdOoyMNInGx2z8YuNmyMJUV2wXDKKYTAlD/cYnBN8oinMj8v8tjSSmY5uAh/ah+8IBXxYgXVpbG0klUQTgdMyTk1pDpLYB3LnGSVhNMBE8qRTMWk0rDaU3ZBtPU5z1O8KIBQCwqLNGMVhtMAc/LxpRSXtLNnUSp4peF0QFFPCtKiID/a7i538eE96dLFhw3KkK9gTiIjj3q63cWHDdKQnhdQnCCMoG7SdPFhYyxpt5psNUqekrgPpo0+Io4+ocy6fmLy4QPViTuJyVJMbbXJXBB5teJcEFnV4lwAWfXiHABZFeN6Kd2jmDrRheuoYlaNc4Nk1Y1zg2RVjnOC5NWOa0Iyq8cF+FMtspBAZHz5dMJgERe8+nE6YEZZ+SmmmNLLW+YQq4KcDkgp8IIoSyPax7dwDauGXKPLFMTv+1rZFBfAzGwhHR9VMRsWq4ZXR04HDEX7AqJ2YllquJXk7kmWLjZsjGNMqZEoR2HQ1+0uNmyOJDmPkjSzKj/cgnINSFg2ZGfDjFc1rZ0gbeShsjtUjCrLaIkwILlF5XSNHLOcsrhHoFFoUYF4ZeUaVkPsR5g95LKuQpNcAE0zhDKMZuSoCe0n9J0BbV2mFKgwbrIoVf7RLoCmCUIBBBGlmkphtOemdOSVl9PHkLYy6YeSpXQ3kG0e8qnCNA9Bl4iCgCJZ8s8d0kYZ2pxPIgrvUOembpAmbcilD7ZcRP+lPI7psQ5JkqWJKN4ZpIFJbW6luYbYxeIfUVXpnM7vOyF5ayHl7IlT0u0piNEV0CJyKUIhiiJK3J1E3Z3mrYVhQAXr/VwiugJaxK1wOCrIGw9/ubbQImxhvZIzLXS+mCIfWHTuWwsdyMJdC6NY1HLKqOyPuWBzq8/piEFGrthQxDPrThK3AJ0+lJRiFqNJKT+ZHNOzEgZUMwncF1MMiW36PEANupOAPLvQrHzmAsiqQ+cCyKpE5wLIqkXnAMiqRtdL5D6r0IEqTKPQUpHODZJVk84NklWVzgmSV5euCcmsTKfvvFKQPABTnyp2WMjDqk2nAUaUN54O5SAmVJ4pF0BT6yF1gbJrkdeeTUXh1afTAUksJuRDLgonuwJaNsSxTGc0d3I/Lix7KbwadbpWRoHjVEw9wZ/YshAyq9TdkyxMdRQk8YW3cYIxSbsJw1RHQ6pRR0UO4iy2bHpwS9U15zflAUsSUn1Cd0jbYQWMD9puDqh6eWKBfJBydScheYf3Zok0F0BeyToXRFbROhdAVtk6B0Be4bpeQvcd3jvQhesJahavc4Nkla9zg+QUsHNCZJawa2Byi9jVrC2SsiTknwtFPLMpaLwydjog7GvoALUh54rYlrrkGEqx4RS2SYe6FknOK2bX6HRWqFy4UWLZ/OCVs2s0MaCAVTK5bLOHV89Ox0sptTgdOCdFZjE0uRXt7ksX1npI3U4oJIAy9VH2bXdIG2nIDxjWa5ySt909mmmlDnqO6UPVFjJTL+XWtmtAkqVURLDn/NS3EOhBqtudhGSsiNaSai6ArAp3LoCsGncugKwqdw6AvDp3vXTuXBDdyMJaEK217twgWdXu3CB59e6cMHkV7xqQD1Pz7iQkSzO1FFpzAWTVvXMBZFW+cwFk1b5zAORVv+ulc49i6kIWrmJqVsBzg+TUwHND5FXBc8Jk1cFrIj5IJbyTkLy9UrP8mgsgqxqeCyCvHp4LIqsingMgqyZeL537NksdyMLkQrMunhsiqzKeGySrNp4TJK86XhOSWR+vcf4KqsBEik5sHPIq5DUONsOUktpGdFzjCmdxH04pVkgU6s5yywYIr0heo8M+9dWnVG6pbeFi1cnTASPKoBrlGWVpji1rNatSng7oQyuJyOk8jnzL5jC3Vt69iML16k6zmEqcUERxYrELueXyGt3OKNFckgV5lNsWQmbBvAZpCLEg70+rDz+3Zl6jlZQhmEwQ2tO1QD5I1byTkKyF0FKpzQWQVznPBZFVO88FkFU9zwGQVz+vl9A9K6ELXbj6qFlDzw2SVUXPDZJVR88JkldJrwn5ILX0TkIy+NBWwc0Fj1VPzwWQVVHPBZBVU88BkFdVr5fMnVzoRBVmnhhLZT03SE5tPTdEVnU9J0hefb0GJLPCnq5WJEUBoVNA+viZJRqSVWOvERUIO52KzBQFBd454lnUnphyLYaUMZrOpxzxbP2lhCK0SZhmNmWUVWmv4aBJblwFRf5boyBZxfaaeiPW/Iy2XOn0mkPhPk2UTxGuKkopzChWnZxPzHnNLLnXIAolsqDy0jFZhM6IVrLElMknheZocXtklt1ruvZCl6Bc6FgHLE4zD1N47yQkSwu1VHtzAWQV33MBZJXfcwFkFeBzAOSV4Oulc48S6kIWphJqKcPnBskqxOcGySnF54TIK8bXhGSW46tjFUWdHPJWjKiQSm5xF+ZV5NMA/QRiMQwoxR455LgCtuNISYDThhGliSv8zCYdWVX5Gl2GCp+J0vaZb9la5tXl0wHTgELroDzFWRBZ5g6rMp8OmFEmaNq8jIvItuozi/PdkyysAF8iDNXEpdS5eW7x4OLW52tQhtJUZzD8KTTeHdFCGhAGygnZg3lk8czk1uhrUjulPPvQQtPUYrU9TJW+k5CMpdBaGs4FkFWpzwWQVavPBZBVrc8BkFevr5fOnUuhG1lYS6GtZp8bIqtqnxskq26fEySrcl8TkVlLTIvNIC08SoO4oPzYlo1WXjWxGpDqTUGIJSJEPLbFAfDqiektFIVLU4o1yyLL0Qmvolijy0mERZByuVLUjCugGTFDUdFRlqfQlgvLxjKvqJg+hDArybuDEpvYThu5ZcXuSRVmMBMVk819SgZEkZ7mSsitLaZDplDqfVoNC0zye3TcQhuRaIb8MfLCFqTALS+mj2UUwCYEsxRUN8VAfJj6YicheUcTZlErF0BWjTEXQFaVMRdAVp0xB0BepbFeOvedTDiQhZvlwqw25gbJqDfmBsipOOaEyKs5pkM+VBWkk5i8nRmz9I4LIKsSkgsgqxaSCyCrGpIDIK8eUi+h+3ZmHMjCZUKzJpIbJKsqkhskqy6SEySvMlIL8iFqI52EZLGhpSKPCyCrPpILIKtCkgsgq0aSAyCrSlIvmXu40IUqTC60VEpyg2TVSnKD5FVLcsLk1UtqQD5MBZeTkKxTekvZEBdAVhUXF0BWHRcXQFYlFwdAXi2XXjr3HNO7kIV5Tm+p5+IGyaro4gbJqenihMir6tKAfJi6LichWYuhpZiICyCrtosLIKu6iwsgq76LAyCvwksvnXtWQxeycF3WzCovbpCsOi9ukLxKL06YvFovOuTD1KE4hcjiQksFBAc8Ti0KBzheNQoHQFY9Cj4eryJFH4V7GNCBIkz+s1SlcEJk1aVwQmRVpnBBZNWmuNtezlezm/mmXD1QbYqTiDzes9RAcEFk1aZwAWTVpnABZNWmcADk1abopXMfB7rQhcmDltoUbpCs2hRukKzaFE6QvNoUDcgHSsZ9EpPFibakzy6IvGTcLoisZNwugKxk3A6ArGTcvZTu4UQnunB3SM1k3G6QrGTcbpCsZNxOkLxk3A3Ih8h9eBKQx4Zmlj0XQFbuQxdAVu5DF0BW7kMHQFbuw14i9zGhA1WYPGjJfegGycp96AbJyn3oBMnLfdiEfJCsaycheWqpmd3LBZCXdc0FkZV1zQWQlXXNAZCXda2X0H1qqQNduDszZtY1N0hW1jU3SE7WNSdEZta1BubD5Ho6CcngQ2tSIRdAVq4nF0BWricXQFauJwdAXq6nXjp3sqEbWe6f68kNkpXryQ2Sl+vJCZOX66kB+TC5nk5C8g4qzKRCLoCsXE8ugKxcTy6ArFxPDoC8XE+9dO47qHAgy/1zPblBcnI9uSHycj05YbJyPTURHyTX00lInm1oJhVyAWTlenIB5OV6ckFk5XpyAGTleuqlc59x6ECWe+d6ckNk5Xpyg2TlenKC5OV6akI+SKKZk5AsLrQkNHEB5CWacUFkJZpxAWQlmnEA5CWa6SV0Dxu60OX+iWbcIFmJZtwgWYlmnCB5iWaakA+SaOYkJMuFzUxp4oLHSjTjAshKNOMCyEo04wDISzTTS+YeDzYHqtw/0YwbJCfRjBsiK9GMEyQv0UwD8mHSXZyEZK2FlrwKLoCsdBcugKx0Fy6ArHQXDoC8dBe9dO5ZCl3Icv90F26QrHQXbpCcdBdOiLx0Fw3Ih4m0PwnJ4EJrSLcLICvS3gWQFWnvAsiKtHcA5EXa99K5kwvdyHLvSHs3RFakvRskK9LeCZIVad9AfJgg35OQPLPQjCZ1AWQF+boAsoJ8XQBZQb4OgLwg314691mFDmS5f5CvGyQjyNcNkBPk64TIC/LVIR8qyPckJk8fNaNJXQBZQb4ugKwgXxdAVpCvAyAvyLeX0H36qANZ7h/k6wbJCvJ1g2QF+TpB8oJ8W5APEeR7EpLFhpZwUhdAVpCvCyAryNcFkBXk6wDICvLtJXMPF7pQ5f5Bvm6QrCBfN0hekK8TJi/ItwH5MEG+JyFZO6SWaFIXQFaQrwsgK8jXBZAV5OsAyAvy7aVzzxapC1nuH+TrBskK8nWD5AT5OiHygnwbkA8T5HsSkuc7Y0aTugCygnxdAFlBvi6ArCBfB0BekG8vnft8ZxzIcv8gXzdIVpCvGyQvyNcJkxfkq0M+TJDvKUQWF1pCSh3wOEG+DnC8IF8HQFaQLx+PF+TbR+EeBnSgyP2DfJ0QWUG+ToisIF8XRFaQ75+8wZ8W5d3V8hCFs8P8/arcz+6i+Ozm65/OB3/6Xfz5+fk/Zr+8eBeFg/32dndZDtblfLP3BvO7+XJFjzy5nO/Lwc18uSsXg/f4fbXclIMP85v9YL7BN9vtYX/YzW8Gz17szyTm75vl+ma7Owwu93e/b6522/XgcrtalZeH5XazH6iLi/Jqfrs6LJaXB3XT1e3m8rDdrupbVrvb2eX88rpUN9zMD9er5fvq8ht8/H1Tv21zu775OpjvB5sb+vbt8+c/e4Off336728HkwEM+TQIQt8b0ND5dMPvm/9Vv2D0arspx79v0KjBYjf/vB9txue/bwb42ZWH290GoGc7dHi7PlMNn+02H0b0kvHZcnMoP5Q7POQN9st/lpOReK032IzH8k2Euz/MD/vR+68zOdIV/nKxR/v26EG50K6qi1eDzfZA96i7tRbRyI02E3SJqLOnX4h4E+qKN1ht1S/Xy4nqHD07x7vQlfluN/86muI3euT42un+Yjy42u4GoMGGXnvhDRaHrzflBLderbbzQxpXSPt9SaN+c7bcXy03y0M5mo/P5qvVSN1wuZTv+nQ73xyWK1yeyqFdlRvcOr6Q755/We4nwdgbTM/Ay97grMgSNAI9l/cNfhoEg3KFSTiSHdJ60xwJuh9NHlcDsr9dj9bzG3qfN6i7eHY3X92W+9F4PPaOY1r9iBEUHR3NZftwGw3m5XLqX4jRxG/BhUbXzzv0fYa5PqL56Q1228/7irifl4drMW3Ptjdo3fDzEJOi/Ew8NBkOxzRbwT3lfK2RV+DtMHaAPPsZXft38cVI3ugNrpblarGZr8v9hF6FZo3bD5+Jf67L+QLPnbhKz45EW49dWc+Xm9H+prz0BtvbQ9UJ/IrWELeN6Nv6y7P1x8Vyh17vys1hPxFyaFCCnIfZ9qP4qO5dl+v3YA9PyA+a7HjDdEjvHmJI5adKtAwv5DP7y+2uJM74NvoIcTQ+H9yJiUkfPPyO6SkfXMwP8+HF95pfaBbIh8eDf5nIj9qN4wFA6EvVKHET9Eqdv+ZLNPMfNE2e73bb3Wj48+3Nank5P5T08HJzuV3frEp8OkrP5ebm9jCsWGO1mjXYunqX6pqYh9rlb7vpUH6Jx4YXop/0nmrg6in7vcl7om8SbDyYTAZR2LhMvPhRg6nGbyYGTw6RemC3puasQLoRMdMZiduP5de9GrryC/5BS9G2x3Wj5zU9jnjfx+Oj5Br+/Ms7X65YQ7pFvIUWjcYFId82YmpoNFAzZfqIfvEaT6gJUn7BsqON4Vo05+7YlnrUxIU1XbijZq3PIIl3hz3x5mg4Pxx2Z8N6ZNflYbe8rAdDdl99OawYjQSiTr670xQ7Ngo0Fs9hriqYD7vt7c19cOSDRyBFbyFYxTtIZOF3ed9YzI1RUHiDRPA6PULcrrAxUz2ijac6DwlWXpXg6ctSrhwaWcD1M/kYmq2t4CMaLU3QiJmhlpDzppQVj1OnJZE+lIeR4PDdGq3+9n0svpEtGTefXKomD5Z7sQicm+L7coulZnNbGg/WXaKHacqdAMB9Ztvqh/taeHxZRxtPt/M4PE8mBNK8ehz7qZod048XDcFxcTa/wTKzGInbtLapdfKIUE0DdPRG8BkYYbUaevJvJb/GitOImGLRwayavy9XQjfAE3I6e9WMG1Xz0lPz7kLrvHjRGXiWmjcSaNPzJ8GFgsTq//E4aSr5SdKcrmoMQV0WT18oRaW+QTZtrPWrft1wv9x8WJUzaumw74362CqGJf6ZiqeMt8rOW1+62l5+LBcz+e7/4Wvts8j+QxKWZriOeL1cLMrN7HK1vLlBe4YX0Bq6ulKGM3OVOjHr1DKgrQLUnzm1Xort178+ffby+dCyeB1fI2RUXL9crp6ModLbgbuOgJUaIa+TrgFN43a9nu+W5V6og9RfT2ho12JuKxsHr8WsbP5faZurEqvRjJaM5fvbgxwcrBBCIAyvtpe3+xmGdyg6M/RhhxZhVoZpmsz96P1VGGR5uiii99Hcvwwuw+AyCy/LdHjksrWc6XIJeiyXOI2JwLvLhRobfTz0p4SmfGrgzvbQY9BULHjQYVtsVU07bbIJcOqLtE3X6/1mN7s+LMr1LZZDU7DXrdMbcPy+RTsJKuafnOzym6HWgD0IRysNLTGyhxOsU5uKyLBqdxh7ofl3T89GQ76PW0vVvFJPWl368+Dn8gBDGNMCpvigJrzQ8cmg+yoY5xoG8m55R/ohZj+WxMEtWTwDkbaLVgIpCs6MVUlQTioyxLXzhmaCN5KFoLjZnHzs5U+IYzGz1YpfD4TQpdetRazck7ovrVX1aOsOGjJY9B7hiR7sD2ewKNbQUyyNIhpOr4bf5t9n3/DUd6I1PWli7pcLIUQkcS1QWN5ID3+/EgoEmXd2mk8mBGUS3r5c0/AekZ1X7C9oixonIQjwapIZlndpwqhaqcXMrls+Ec9iIk7mlTYm5/sdxNacjCya6V/G9BWspQ9LtHdybLrFnj31I2aCMnSrXYAvY2F2f5EyRKh+Widq4Vk1neg6tssubQxNeaDEu5j+/3JKtpCh5SgrxMbUQ8kKFynRZgfJOg3tmrhs3MEj1PZuHjGGnx7Rhn/pif7T+G5u1+UOwmhUP6O/UrxqeLm9xqouXjNUVuzseTiLh0SX5eCnibKRBTnHj8ViTXJqLCfHsLZ81eoFSVnvVEBWfbpdCj0ASscBc3NF43O73mB5uis3crqo9Qq30S9QMHShqUSl0PSOxljVneOWR/0VzbFvV+c7wYFXUrO5otGQEN+PllX9iKbdflxuFp7Uz8TU3Ehd7rxJ/xMznH5uoK0vv1SzjzZED7friYCVCtZEaX/1xOxi1Yq1q6nrMme949NyF6zaFWvJI51bZOstQn5usczbs/7UpJ973VOeN+0bLRkN38JEeXY3++Xl66fv6FelW85+ff3bq5/f/friDb78j6HtdYzmAm/o0uQ11oP97FlX05WaaeFZo3MWwUI/pEqfUAtoegkJSkbbieZW6m1jvZH0rheaR4/sxGtPmUphGQ3X5Wq23y/XGG0ht/Hvar/A3x/Jhrz5ZKXAnwdvxSq6m+8P+8Gi3F9CkSnVovjksH2iTiAWS+jUu/1yKwXFc/8Ma9Hgg9h9uz1cbtfChr/dGwpVYzhPzNpqSGU/nqG1b62NrX5OL/v0c3fUqeo59HZoWfnph9bY4+ZJvfd+19xzV8bW3fiEzSetlC5yHndviF2O1LVtd5/4kS+Z7RdHDWF/oG3MugfeYrG9mgTjeqNeuzb+KTBViOMuOYj4QyXA0OSZFIlnuITWaiqS/UF6Qorwr9Uj9SpnfaDaWJ5VvCifUp/sz5T+rH5sj+GdL9RTcmCOW5wVe7W3749Qy/mievNMGQkKq3rWNItP7gdro/P91I6v0GY3X6WgqFfA4yaO2EMcHzGbAyFvWwlFgrb4P6y270fDR6LJOp+Igw26UR5s2E8yKkAy4oBXnWf8Ks8l5O025quOllRPcCNm79lq+5lOMwjp23Az34B3l5sr/P2E/vmu7ZBuPx8PeSQ6Rn4Du/e4X19t4Q+94ya6nHWeGvonmGlP5NwU5p68sxotr55X6uLV6nZ/XR160Mnren64vAYT3VCzjXPXt/Id0H7maMhy82Fws5pvNvTL/rLcYD5v5X69gsFYL/C6w1dvQHsqQv6/+fvg1YvTZ67W01L7Wam4H5NebmGgrdVDUCM2i9mH3XJBt/3tOZbYZ28nIxLxnrkKaCdJl7vtnna+Zle7uTz3HYETvMHl7e6u3lGWTf9PMSvJiF5uLjGKyzv6DXokLdXbK0z61a08OcaKUM4vrwfzxR9zDNJhsC8/rOlfGiholruv4vC2HpJq/gntaDfffChH4v1n++v5TTkNLp4EDc24vDpAfC4/XJMBLO6cnnsfL7zj748DfXPiZr7BjeIBXBz4F4MnAkR+0JTH1ZwQR/KBycAfD/4yoPFQT00m2mO60aHGTp6jLpZ3mAPaY/rLPNEacWwnjmpvIQmE5jdfkLV4cwaG6V0APl9j4ZiIVv4LtdJsyXRUt+lH6sZ/DY5f/DQIxheyqXjZ8dmvgr4fRSvEG0Y0Hp5/5lWPjtvXAu2afjopOapihZMz6le13f0eYuRO4x3ltvBhvtzsD2LGQbRsMS3wqZqwci7RLMPMv9liIjam03u5O1INsSRGcH4hp5Q3eELn4ZsrTZp+pONjiABvcIs1W4jcE8zR6IlYYDZ7tFy+rj5kF2Dj7lkrH/Q+Usu81nePA/pWe35Lp9pkYxFwdRst3ReqyY3vtCM6DIW6pMi+nn9Zrm/XI/2Kp18YBU9W2/EjavLj1faRaLQ3wLfXS/Xt9VJ+WwnuPw/+tpR02aMtJJJo1w125Bfa9FgelMInCEX7UMs16YkkHaU8gIpMbHMLUSJFgzx5m4tzN8VKGA7wEjX6eHX63/qY0zVjbqtDFbr7OEerSbMXClFteP958EwZwPNdSXuJUox7NAnlBuJ2hzWRXGxI4g5I4qq2ikm+uCLiCkjB796ACFt/Duhzo1VoqDS5Zxivy4+jkZ15aoTwnCD6JERjwBZS9ogppgulRS3J9PXg9n0pPQvopFGYAdtVNTp0Mj+hc/75+Lw65Z97p874lR080b0I9M1+XKnOU0016q7rWP2uvDxsgVxt+JNJNplqDb54fFwQRW80Pj+5eUnn6JNqA8xrNECZmuJk07KBSdMY9kFz82syUVtfmDJtagmRf1fv5I8nk0CAHL+a+hfS9FnMdx+xcH95j+v4l/Qh/HNHc6bUtp3v7GdH43HzlIBupX7Sth2pbOvqWJ8oV52jzsfet+/jpsV7XJ/F4/U2i1I1xuemAaaoVJlA09qSmtLLpnjPxXR90QS+GBvQF82GVOvukX+kj5R6m9VJpukjo9xhbA4wu/IS/K1NrNVqJiZX7URxerrfiDVCuAZWm0zHMyfobJcg1RJPlLOr+Xq5+goqktug9JUYDx4PhrPP2hETXquZmXNtEFSbjB0HYUlUGy2fh167QeOxvmZdHnarSePcTwDu1u1NjOpyvaN49PDQVCzSjstJS3rgFeO/bq6WcjNX3jNuzkdc/DFsmRaKCg3bWdjMRwafELa3mRE2YXhkO9/uJ8NXz5//PHv2+m9/e/1q9uy3X//xfPb0FX3x6t2vr18Ox+O/mvN0fTs5rgaykZrHm+99LMubxXItHafG46lvspS+Bq1vlXfdA/bqzYuXr9/N3j399d+ev5u9/u3d2xc/P5/968vn6Nrb3968ef3rO3vXbmodU8AFP9A/rd3yjZAzaewVvheEuRcUoRcmqdH8zYeJ3bfy+O3bsly8LT/d0qbGaFq7cm4u2jtUwn2zvFvOpVJlsy0/l6Re7Cd4w9kar1putuvlHB3xbjzhuyn8Q8c/bMxHlWg4EhUtLKHmQLEZLjbeZv7xyU+LOaSqeocnie5tb6CWELQk9JP1bRN7g4Gc6M3+K4yq5hcQJ/pcwHU5GZTzZPvU8ulmcLtRChN0CtJ8Blfz5Wp/NvgFpCF9Q2h2T+hwU7wfBvHtBroYQPEoxhGW7aINK9w3hQYj7gYyLMg57VnMoRXP9+Ios1xDDcaUId0b7b8rV19b+3RCw766gmCdwYT01K8wIL0DBmh280nMnNGZHyTeWZjAUhh7+BR5Z83fn5DDqPgY48YM/9NnG9HlKyB/7a/tbMzjMz+x7MXdQHk4CvR29/5QQM3zGNWMU/uNkrgTIgcUqD8upjrJ629PbQyCVz7uaZbsy/nu8loJePqM30YSZYwpvhYoj2VbPNLRJ0NSvU9tW4qOVtJlRNwRPBHvGv8gPlgek2NTL6Hi4/jsnXmjUnonVSvFnWjfeXzhWae2HN/b3WSkHv1xQvMkTH4QbxMmfuz5Hgz7cQeHiEbSLtNisv34FwL8S/3u+OLHiYC0PENUVFui8vHKRfiv60vRiU/oBN30aESDhAH/QYoTmzBxF9ubmdgkogFrifC3z56/evrri9fDEwo8GotJuJhVVgCm+kSb9e3LmP4TjRO6MaHvn8KjSy2s6tLNJ3V+gnsmitVOvWh1cz2f0cnhQVLGE4JISmpPE3QT2uQb/ff24/iMhLLVwVuQfrd9P3+/JDNoRsSvjaIZ1puZglN0HqkJMq69wfsxScehDr56MaFJ4K0vyQrbQOVezEryKJ6sL0/AlF8uV7cLstN22/XsBhrTkhQtMs0nw38s3/799Utv8H9f0k70plwNfiFLklT7J6QdLa+Wl1CZrsoPt3jV3pOHJtDUlu93YikZ1vuh88P1ROxPN7YpxTbvUVdU+7Zqquoe0tvP5IW6pMdoJRSHX2J7tGUeVdvrpht8ywv+St9bnrQ83688zefd4qT88bibrdqqbftBEPz1c9MhvvosXeDlE82N4r/JUXny5u/HfdnjJnD1iLnpq++hNvZ7XwoPIOURpMy/6+WNN3ju6wdealtXEIXeia/+7/zDB2iOLqE1z8TqvPMsMTYOm8LKTqKzKtuB380nMrvf/eeb5/KWToMSdwq1Ut76VviRT6+GUtX8tjz3w+9D6cZw3KoNvMAfixuH/1EDzJ6+fPO/n1JYAATlOW7/YRD4ygGism2OC6585/h74+Gz2xsyl0bfqvc/pQZE34cVnH9sySjxBtBCBhSYEuH/OBGbBb/8+vr/PX81q7ukFlvtJR6ZnRP9rbDXxjIqaVJpsL9vRJzQRAtJIg0WPELsuvmgMVJjf/M32Eukw13RVjlJrjuxdUQHKpsPh+s97ZrT9do0HBDryDOgw/VyT5Nud7tp7pML47HfuBzo1mXDZKZTcXnX99nnb5/P/XihiCqkyMinYcRfFF43oIg4EYpF6kzV8aNlKXCW5Z6WxFpfqr6kRqJ92t6LInzrCF02xgM37T4SN1TjQ96TsEd3QroS44zIRG4akPIZwY/VY9DFFssPy8NI7o5YTFpt36TL4G2fkKlunc0Xi5Fsc3NgqxuOA9UWswpRCuMGDXUhjQGvFCH0sLp5gm/N4DI5tW03p+bNDXZQTW/H0FwNf9t83Gw/b7QdTrkufJPg3we4jFa2I6tkVJUeVKWMY/rqXDWBvczcdK4zNw4LDXmANlYZDbhruWlGXN1sb25XYm0e6V2UTuP7ybdq27B+p75nKNYic7dPDI59307tKYkNxB7w3al9x+8V32GdqzHEnpJstHiYAtM0n2K17ShWi++D/5INsJx7V49Z/ZvEG7+jm2He4A/1Xk+AeuIubYClKwNW1N3yy0j5gQsvdW9QRb7sK78s/PLIU7C189UvsAtaB0xPIXDnH6QQhpFf1j5Xg8pRUzuSFKE1N3ghDGJa08VD0tWFGoevmidMVaDi6QgbMSLlVzO+5hjHKUey/HoiQARXqj1v6c6hBaXpLu9iY1u25rhpaISw0o/YvjXjWKfyn4umdBWn+o0YG7k3LCNrxlXwjGVzuLlxrHvktcWqZeNYdNWybyyb0r9zrN50YudY8K0cxdpFVo/llVNQj79V7jJneDmdHo6eBDJuSyx6XsMDs7kijCRWTTXJsI1pK3dV5X1HbtjMlG8m2rYQK+OH5caTFla9zJKeuL9c3nw9E55Dla64uTzA1qhF8B62ty/cdAUIPlTCWNBOnewIEUd+G5uxuW4A8Wx/NTqc3dxcwWAWrfA2sN3pL6+ypzfjR/IVP+wrX5nV1rteTkJPeb98viaPFfme6+X4x7NcyMHr5Y9pkkTpOX57NAm1xex4o6XNEm21/fF6qTV5vVxMRqvtYzz2ww9hYzZLPNww/mlCiGjaeqltnhElzimGGN8+DhqEXG21I7KtFB7KEQVLz5Vy5Kri82rPLq896Zt6oRBJdZBqNSGOEgmGNP7ekhvcrlR7hMe3Y4GGsdKQSRtl3mlN0gLUBz8OQpO4lQhpTPuD2CqchWJjCq9sdhLdRiOkwIXxojzMmkqm9HirV83JUKuNPvREr9GPPa5gyB4Pnwwfa6OGq+vtRnmc7SfDx8OzP6B81FxmM8o3k0013LNgIk/b1cdwok6wj4M3kd2dLmmnztz2XHoE0DRSqperjUN5km+9w6oqH9+9H9WB1tUKJxbDao3D0iY8bBblbL+YXS6bK5uKXJk0ZP8JxZqUoPLKq3y4ZTggORtOHymrEXbCRygNIixQXBjeLfeftquhfkE78vHqE78LQ44TzdCu5kpedVX1VHZUnNWiZRdV09rnA5httEpJzOm553vnF0/qT4F33tpcFawgHjB5c++pt514GTnS68Mt82UQoGX/V2YvELC2IBVYYaSKMJNQ6DkoNu0zEvrZyy3Xw6LqiDyRUhxn3i/lrZ7LQX98qppX7dlWOJ7M6CASOqhXWLdz642mU4MjhsD7YzJVA42+LkqhzEFZHB/X69Gw4lPhnSZ5dHhqwxzK8XY92S+my4tH+PuPU/vq28/VjgHIGMgHPPp1BpG+2tafMELXS/UpnAhE8au6rfokb8Mn++u0H8zsXanEXO2HS+q86PnwOCeHFz+IznhPgjMvOJNOueKbox9u/+vEJJ3JrVU5d+Q3+7JcTMQcax88ksCo4l0F7ZqyWt7Qc3BO7NRw5firEl58hxBhSk4Mo1i3pHTbYNK2uVpn8owsCI+n9bn9Meq1Po3clytx38S6b9Z0lPcquahmn4xirj1YDk2Ds5kO4GBPKyCiT8ifph2BDOzxuWmw2ey1yYQCjy++VxHCxwDr7/pL6q200fA4qOjTMTpofE5bNdKxtnWTvnCPz6UAt07S1nNaniQ8Jz59H+trmAfO2HvVvq2ndri9zXa5LyewbrT/5GPdzhuCI8iHezP59v2o1rbSBNGPUIYqx5f6qZZAO16Ybi7+xxK9yoCjgx6X79ExsGlcRzZJyplRLiJcaFZbbhO1izzqNsqbUZWGN4nhrHC1n8g8PuZq+T+O8dHQh8/a55kw0etX6IrH8M3rt+964d7Kl5oanfIQp4FVbH8i+EgkhdgI0BNLnHI3u2ilkFAh3XOh2NifxBT3qu0Ky4aH0pFEiAppgmodvfBaOx3apG//fCHFVihM/ok2yEaf484vT+S9wcl7NyqO1X71sqlqfJlWrNbKGKWpF2LF21RxJ1NBs5a7qv6jlq5GDK4es6eH7FmD8Vq80uU3eSIcz5PROsdgHaI4psnw6b++ff3yt3fPh14VKyizspAdcvotm9kx51WrcVO1YbHX3BPHnpbo6kt1tCkF2FFlqNNe1Vmv9D13gqPVdhqcX7SMA80wGCm9fnoeXni1V1+zI+uOSVsp9sSCp9T6KgRp/GN4fiJiazFZV+r+2qrp05pR6TKGtu+J13utzRi9x0tvHdiNNltEfBVXRU6zywupSTesXf1HbIvIg29xMhFMJqQ5SDpJ54fYfKpyefl21EHOp8Jxxo+hjg+UPoLvhO8MfQPQc8VTPv2Pb79P18EJFxfNwUW+6oRUq9bhZsjaKQO+Hvib3fbL18kcFjwGXvpASBrXbBF0qrTHELb9QrryLJZ0CA9ocbQunK6UE4wcYbn9JI/az/JucOmGAY2guaGm44HDqxyKMzqHr+UHOcHV3u1v5L6w3Lc5BiyQP5W0PeVulNzMoViX+e7rQPoBkLQQsUBLYrRqu+esOsdW+wPHPVmOr6eDZ+ljcWhW5frTuMe+NWHydH2fLlV2Rx3/5hPG9qack3uBNreEGldNpp0ukORexZTTT3VaR/eBmywqhv5GjnjarS8ekzCsRZzWYDVxm3qi4Z2q1FSrQ9Bxid40PVLfPH3xK/3zd+mUSt6aFgEoDtgma937FPdR6k5IRfvieny4ClbBQ00h/9Ebid0wGa/RFH7/hJEqhqNaIAy3vJW3m4h2TSmoyqt+DVvSRhrpu2l48WQ1bV9UB4FrmJV00aPbxj8qWN8LL36E1vJFu2bxJm908fEkMN4gWzDxLeLNlWS/vHz6bvb2+b/97fmrd7OnlePtUOwJTo5jqXYVew128SOdo0Tsju5uMCW4CymJZsLXs3FVvAGj/qnKinEcM9sSZB+21Xw9GR0fFAQay50Ig4gTmm0igi6kW+tPgdcmKsVETY7hbupO33jKA6qnh7sp60iFuslYNtzzL8auk0gHMxGBaz/h4l/Ebz9a3GjflLsn9enX1epW5o+Te3p7edQnPb4qh4s3f5eRizdbubgpb+OW/+snpYugRxQQNV+PH63rbtFn9TE0x0bsEB9NjiPDaVrWqfwi85167x/me/9ovte2F1aPwESCPfn0aDTaTelJ/KXobpk7CyFnajLKl9OIjx9p9MTX9N0jbZrYGtEyDQS2YQcI+kpfeT1xrJY3Vv/hMnFTG69Y+sUr4TP/y4v/gBhWrD20NmL42yvlU487xVw95axpFweVo55UVgxWf0z0G5k8/sS4U+r+0ElulBYq6dnj32jYAl7tJq72DKXzpeh3n/9lpZtBrfuCXySXqHmla8Oe/Gr5T6nJ1VOwcc+Jd1hEm4eVguIQZ9Ir5pO6FJzj2hmtIhgaGalovwNrScPPQ60/9fLxP13RX88wl169e/HLi6egWj2drGK6e3l4wI5KJxzhKypdG9XBvUhiIA3pU3ce9T95N2mJp+6tzQRxZ/XJvLv2V/0k75QHgjtPc3SayNynmIZamgP13IWJWOuZSphLXKFmNp1CpfNmM3OAGgDxu+ie+E29zOIgKtwjVePJOxS65AxqUr21Js6Ubj5R+vYgyOMsDWeL8kPkqQ89tRPyM6oVRXWD4jCP0zTvxjlRMQEoWe7ncREnaZZnQeCMQn5+QEmiICmyIMriJJDlY51Qqh7lWRFRbdKsCGQ5NieUTLaF6qVTjcqAijXFrigi3352VuRRGFKxhzSKk1DWZuonk1EAwXGAT5Y9oCFO0K0op0re2b3aowbZT7KiCIsoCXJfFmByxKFhpgFKqYRFEMdhCIK541QDnVFN0Ti1T52YyQ5URSzyCyp+HYsK0904J9gBrfFD0D0s8HeW521q9aOEYmyoWijVKErDGHjtKdiPonoU5gGGOA4iYouiTfJ+GEkoMEGURIWfJxF61JYTvSiKTFmMoQ2oQFQSFlne05iT/OA4wif5AaOTU8VvQAUxFZG6B44a5TgOUh8Sp0hS/144apipjgvVuqJiX0UPzTv4IUvStMC8KZIABJPjE0YJmEzxlfzQzw+pqItG5aNT/NONc5If8iLHw+B0Pw3CzB1F0YrmTOBnaZEmIJkziuoRlY7N40jWoncCUCLLp0pfeZ76QZrL0q4uKJXAIgkaZZEfp3lfUzr4wGlku/ggTLKAmCGl+sTZPXDU6FKhvygEahCncX4PnEzxZQDupkq3WYB57I6jhjmnwpoQoamfxrEs9xqEhQ8mI5zQUx961aSQ+CnKY5/quyn+PolzUk0CheIoDv048IMkDZ1R5BpOlet8KEnQKcIs6+nTSTWJKATNhEqjg6PceyTVpJCK8mXASrCQB7ErSqDGJRQtCcI4SwDEo5JFS3Ia3w4tKUziBGpWFsVp0NurDi0Jo+OHWRSBN6F19YzxSW4gHCh/eUGF0qI4yt1xqnGGuhalRQ7dL899KS1iUjMCxVXyQy83gCUTH8I4gcKVp1k3zmluyMMggnYNnSsLfXeUihuo6DsWTHQNi6MzStUjjEgeUdXcPA0iZ5QjN1CdwYBksTNIRSTS8lOqpg1tIufRyMYLLqPbxQuYcEWSRFCH/bRvfLt4wQdHBpDmEeyPJLwHjhpjyL0izSC9YMZw57CFF2BqZjR5M9JDAylzABplueIp+aFfQwoxulmo1Vs+DXNaQYKiFgUhtDsMtKxp54RSKUgxGVNgiNgPqlXKBabuEcYXMhnNyaFrOcOoJRziKgPF0Thoo7krSqUnpVTuLwmyOIfJGvLIZFOUXEa4S1FKUioVmEHyUb3Ae+DUg4w5XJCtSdVJ74FzHGWayHkE/kpjd5xqnBNYLlAnYF6EkqlAuEysL4Enf2fsJaEtGCZMwyhQbTmBctp0LrDihlEaF7QTlDliSBoVCRQArN1Q8/NU1rB0wKg2OCAWgJNQNVq15PIx1B4SZgnEHSxMKu7uBqGkFGiLVog1rt7X6CGMzVrmD2rH1KfCk9Ct8CeBUtNJ3o6Jj/la0G4Y5n1cMZALihparJAxbfkkUMkj1oS1rAE+rdZZLAyoPKx6lIGnahj6wFgDIrKaClju2XFkTuCcnPoZjG0sXokPVg6y1BlFCSg/97HWFtBek9y9KVWHUixrPm2JHPdpXGCUcApouwfmRaZtrzjAVJsZWRzC4k+hn2W19dVLJwsfOI1wBydkRRDhtyKEEpFmzHlj4QVIhgTaWRJHURQX92lPVrUnCX2sbVRCOivccertOYwybZrHWa4WSRguQZqncjFRH/oXAtpzoqQFtHcuufM0zulDhRQLF1W7h/qZyD1mJxS1451R9fgAxn8Yq50NJxTVoxS9IaNQbMXGziiV1IpgmWIOY4FMpQ7sglJLrQIrQhpCyw2gG/GoZDtTcBnfrjOFLAowial2VVz4Pb3qOlOI/CgL0hSaCJaHe8CoQY6hDhUAgxkFznLHqYcZNrVPFe6zNDkWSKb4v8Ps0+1cZO65i5JG2pZnIpywpJjYf5abyvFO5BnQ0gfvhP/H5+1g/l76fYisaHUkpkzV8+bv7Rwuf+y3m9P1i1Wc36dZnS1Ypb0fybNgldfXEz643vEQuhkSKpz4KcOM6GedS7tOsC1C3ym49sNgPthfzymPCOVhGIhyGZvD8sPt9nZPDo+Hcn7bCAo9phuZDKZ0QCqSaqgKY5QochBQlbGxzKni6z561OSLynMQvd+UMm/F5ubsnyU6IitZim6OqwLEeEMd5TEXR8BVzuOup95vt6vqFFf2gf/A1XLXSPbcuFv5GVVRO8wbZZ7iZozl8nSC6H2T1rpnz/Xy0JMYGuTbiIAEylHeGLK/DOTNMhe5/kRNi8cT8Ya/DP67htH8CdVI/ld100i2/KdBuw3C5dKjlImipJiaMNPl+XLweKB7NzWzWIvHcMeIHnwiP44Hj6pxOnVZtEJzUjzST+YWVz3SB03cI2Lt6f3yk9aquQGgGumJa01fEFyd+u3w1fdgQFkCSznbUMp2n+Jf5WeZPd430votr44ENFHruTR9ElxQKb+JetG07a4tgs9PPFx5pshHG1FFTQ5rUJmSwFShZiLB5UJG1KqpM62ziyt5VVcZEpL286wWPRMSgGcLiL29vAjKlhC3c5GEeTT0KFj4fHjKjWizPYpGzQOpbhPN7coPaYC2zeo2nrg96HZbEtlCcW83zk8aTMUo2n3qm6lIGS/u0jyYKe+Mp9JUqKBqMSOFMK1m6mhIM098JaZgo8pqnfKzqktDL5oe26YH5NSJ33WPuhrhRD32+vr4VE12jfIUo7pZiBRL89VsCI6lHoqUxKutKP3de9/1UuaWE21tRJdqwuonSoiusI5Lp1zZZXilDBcciapensxeuvdEUnJZf9yTEXSedBPqWU3f/P14nTK0qWVTZUel1PNVHvrKUX+z+ko3rsv5/pZupfVv31hM/zx4JxJ6kcSSidvJrV8k+ZKqR+2MT0H9KxKEi8H7r+IO0jx25Yfl/lBq4DKoVRb2nkqP+ipCjXziafgfqZgAEUBb+92r7JPCM2w/vGjGnNZRP5W8UrHfxOTCkVw6QtH4VjNb5JiX0wzQVEV9Qx6rIxr9RkLkQTMjsqRPHVzecE+vsOXy2EiNX+XBPxYOFVSfKNpvGnFcqqVeI36q/lKizz5PWsP3eWhxv1M333xSXpXy89QXmfCFq6C27DQvdgRpi+Dr6vUUeuzVwSdSqIh4MjlEJHA+qa+BXOm01RcG9vutTFMpb5CMTFN1Bsl6swN7HVpfyrRR8rtNCSW43E3szZayXr1APSG/q1TmWZXkVF5clKvDXDHrCUxdRqy26jn9y+ul+vLzcrOfqTIfohETTT5hLROZMUUFiG/fqaK30s2q+r8gFG5vTGWbdqg05B1VfuzmIDPWFiwu+JL4U2UzmLcYTJPU0oCYSH7AHKd584gg9Fq9wo1xvvja0grFs/SQLMlgz4lbTZWTANpzo8AbhLoXLGWimlRDcbYrMT8vy9HwCa3eMz1kVuRrwM0k19Fa4bGpmFEIebE+ql6oxdH+cNVcK0KjLwaMIvJfJs0+N/S4ug22dOtCEdcFjqBD8x6aYtOqZIRXVy6Z3MeaayJrySi+VaNRrZfnqnZ8S5OQNS9FC6qJ+L2Fij43R83WcfoRlVGqjtEg0GrZslFaQrhqbtPOrmSwILmsaFfpTM0bpVSm2yh90F7mzVJMOZVPthQppagQDcZUxsiSmki6DG8/C0tCufE/e/23Ny+fv3tOsVT/9uuLn4e17y8JQk9mrJOq8H463GyfyAskkOuvGiVpj3lrxI3Qn7Wkd9rA1AK4JckbEpTkzkjlqRHGQ1N20/ioq0fF0pSgLeEu9Na6df8tmjfWAVqCXzr4N7sz7nxhtUi0njRf1aQdTbN70e4fL0jfatDvz4Nn19ttlRir2q9Rc7iyN8qVSKYns2NVZSiP5YL+UFY7JYyTjvWiia1pUH+lpoGWIUuWchCTd1bS1B7pElbAj6vsVI08ae0smsM3Un4pxVK64gudU0036KaVuFks9/MPu7IkzZNkhFCADMPtD+X3fzE9TiCTe6uxrkZ6KO1TNR9VgMur17P/8/rFq3ezN09fPX8pghJ/ff327YtX/zZsayONuW5MG3P9bplYtWF3HOO6Me001bpmIRYJqZ7JfjfKrYnb7VqKLJQ8UOnCLuXiL0gulmtQXk+dic9TWdat9ZbKiJIdGbeb2tRwaE4ZXyt7qGGySbSWwdawlQDTtotUxIEii0zLIwo67k/aQpSAbl4tuCoMpOpDrYjbLI2mLVItFw9hfQjlhPKcUQmLiaV9I9Gl6VC+VIR2YFi/yY/VOli9s7YL5ed9J+KONk1msL2qy61aprTwlweVy5EXy9n8UYHlMwpilv1UCdtq7ty3dhIb5i0NlXzMon+qHJzyTlm1XghcWXIXQyCqtzTHZSrga23WKORiyKr/I8TmMSNfJVmP6c8HMv3f3iaiRDMXWk5Rteofr9a1dCt6VS3E319Hxo264qTrSvioqUo0k1o9bRtv4t6GEkWKuZ7YczqdqneK9KZVBfh6M/iYUlSW0hxUWaDG7dyix8wdGIuWsKrTjJ7e6ZhWpGsB8fY+DCGy/33zp+//H61oQ8c=')))
SPEC=json.loads('{"code_commit": "a29bf4ba874fddc5ddce09abae64ff09e3be60cf", "c3_commit": "7160e132b43e01a426c344dde7de5407abf9fe51", "c3_output": "outputs/lanes/c3/devfit32_v34/sc203-c3-v34-ablations-paired32-r2", "freeze_commit": "358a4e64bb7094e3f13d962421bdbb89daa95906", "selected_arm": "IAD_PLABELS_VSTEM_SONIC_w0500", "selected_w": 0.5, "seed": 20261120, "draws": 10000, "e3_grid": ["IAD_SONIC_w0000", "IAD_SONIC_w0250", "IAD_SONIC_w0500", "IAD_SONIC_w0750", "IAD_SONIC_w1000"], "same_w_e3": "IAD_SONIC_w0500", "frozen_e3": "IAD_SONIC_w0250", "control_grids": {"no-prompt": ["IAD_PNULL_VSTEM_SONIC_w0000", "IAD_PNULL_VSTEM_SONIC_w0250", "IAD_PNULL_VSTEM_SONIC_w0500", "IAD_PNULL_VSTEM_SONIC_w0750", "IAD_PNULL_VSTEM_SONIC_w1000"], "no-vocal": ["IAD_PLABELS_VNULL_SONIC_w0000", "IAD_PLABELS_VNULL_SONIC_w0250", "IAD_PLABELS_VNULL_SONIC_w0500", "IAD_PLABELS_VNULL_SONIC_w0750", "IAD_PLABELS_VNULL_SONIC_w1000"]}, "xband_members": {"1184762_deg3": "1184762", "1184762_deg4": "1184762", "1290444_deg2": "1290444", "2061686_deg2": "2061686", "1235226_deg3": "1235226", "1487921_deg3": "1487921", "1514378_deg2": "1514378", "170274_deg1": "170274", "1707899_deg1": "1707899"}, "kernel_ref": "hngnguynqucc/sc203-c2-v34-r2-pq-support32-r1", "embedded_hashes": {"round_two_source_arm_metric.csv": "f73378315977f09cd8f654b58f2798fabe40e4e3bd8c819c00a1a703953a41ee", "devfit32_tables_v34.py": "5dec8d507161e29b854388ce06c13b5dc824c644638e1e91edaa817d4e4acffc", "matched_power_v34.py": "46059c4e5850bad843bde8ef043c3a94013d3ee3262f96f32e3030080a413f7f", "e0_focus_v34.py": "5cc943ee575216ccc4f890446560d247be691d7be61227e3b86fed1a0e298d3a", "xband_pq.csv": "2d36792ddb4857f1d5d21a26c7fddc7ba35a6c8d2c87eabf8cd109767cb13294", "joint_quality_v35.py": "c2adb4de9cb4459cb7d1e40b1f887639c631117326eee6d50279ef9ff92fbf90"}}')
"""Compare the frozen prompt-vocal operating point with round-one E3 on the same sources."""
import csv
import io
import json
from pathlib import Path
import sys
import tempfile
from time import monotonic

import numpy as np


PANEL_SIZES = {'DEV_FIT32': (32, 224), 'FOCUS_union': (28, 140), 'vocal_panel': (17, 119)}
CORE_METRICS = ('pq', 'mel_ssim', 'mmsnr')
DIRECT_METRICS = (*CORE_METRICS, 'lsd', 'kl', 'visqol')
SPECTRAL_METRICS = ('lsd', 'visqol')
FIDELITY_DIRECTION = {'mel_ssim': 1, 'mmsnr': 1, 'lsd': -1, 'visqol': 1, 'kl': -1}


def read_source_scores(body, arms, *, require_all_panels=True):
    counts = {scope: {} for scope in PANEL_SIZES}
    scores = {scope: {} for scope in PANEL_SIZES}
    for row in csv.DictReader(io.StringIO(body)):
        scope, sid, arm, metric = (row[key] for key in ('scope', 'source_id', 'arm', 'metric'))
        if scope not in counts or arm not in arms or metric not in DIRECT_METRICS:
            continue
        eligible = int(row['n_eligible'])
        if eligible <= 0 or counts[scope].setdefault(sid, eligible) != eligible:
            raise ValueError('Inconsistent variant count for ' + sid)
        key = (sid, arm, metric)
        if key in scores[scope]:
            raise ValueError('Duplicate source score: ' + str(key))
        value = np.nan
        if row['complete'] == 'True':
            value = float(row['value'])
            if int(row['n_variants']) != eligible or not np.isfinite(value):
                raise ValueError('Invalid complete source score: ' + str(key))
        scores[scope][key] = value
    for scope, panel in counts.items():
        if require_all_panels and (len(panel), sum(panel.values())) != PANEL_SIZES[scope]:
            raise ValueError('Expected the complete released panel for ' + scope)
    return counts, scores


def direct_contrast(target, reference, metric, ids, counts, scores, stats):
    pairs = {}
    for sid in ids:
        a = scores.get((sid, target, metric), np.nan)
        b = scores.get((sid, reference, metric), np.nan)
        if np.isfinite(a) and np.isfinite(b):
            pairs[sid] = [float(a - b)]
    coverage = dict(n_sources=len(pairs), n_pairs=sum(counts[sid] for sid in pairs))
    if len(pairs) != len(ids):
        return dict(coverage, status='INCOMPLETE', delta=None, lo=None, hi=None)
    estimate = stats(pairs)
    return dict(coverage, status='COMPLETE', delta=estimate['mean'], lo=estimate['lo'], hi=estimate['hi'])


def matched_panel(matrix, grid, draws, match, crossings, metrics=CORE_METRICS[1:], *, fixed_index=None):
    """Match the panel PQ on each shared source draw and retain the point-estimate roots."""
    means = np.concatenate([matrix.mean(axis=0, keepdims=True), matrix[draws(len(matrix))].mean(axis=1)])
    # The C3 kernel maximizes control fidelity at each crossing. Return all effects in raw metric units.
    signs = np.array([FIDELITY_DIRECTION[metric] for metric in metrics])
    means[:, :, 1:] *= signs
    candidate, curve = means[:, 0], means[:, 1:]
    gaps = match(candidate, curve)
    keep = np.isfinite(gaps[1:]).all(axis=1)
    supported = gaps[1:][keep]
    strengths = [int(arm.rsplit('_w', 1)[1]) / 1000 for arm in grid]
    intervals = []
    # Each metric can attain its best control at a different crossing of the panel PQ.
    best = np.full(len(metrics), -np.inf)
    locations = [None] * len(best)
    for segment, lower, upper in crossings(candidate[:1], curve[:1]):
        if not np.isfinite(lower[0]):
            continue
        left, right = strengths[segment:segment + 2]
        start, end = (left + (right - left) * f for f in (lower[0], upper[0]))
        if intervals and start == intervals[-1][1]:
            intervals[-1][1] = end
        else:
            intervals.append([start, end])
        for fraction in (lower[0], upper[0]):
            scores = (1 - fraction) * curve[0, segment, 1:] + fraction * curve[0, segment + 1, 1:]
            for k in np.flatnonzero(scores > best):
                best[k] = scores[k]
                locations[k] = (segment, fraction, left + (right - left) * fraction)
    result = dict(target_pq=candidate[0, 0], mean_crossings_w=intervals, draws=len(keep),
                  supported_draws=int(keep.sum()), missing_crossings=int((~keep).sum()),
                  joint_fidelity_wins=int(np.all(supported > 0, axis=1).sum()))
    for k, metric in enumerate(metrics):
        lo, hi = np.quantile(signs[k] * supported[:, k], [.025, .975]) if len(supported) else (None, None)
        result[metric] = dict(delta=signs[k] * gaps[0, k] if np.isfinite(gaps[0, k]) else None,
                              conditional_lo=lo, conditional_hi=hi)
        if fixed_index is not None:
            # Subtract within the same source draw and restore the metric's native direction.
            fixed_gap = candidate[:, k + 1] - curve[:, fixed_index, k + 1]
            change = signs[k] * (gaps[:, k] - fixed_gap)
            sampled = change[1:][keep]
            low, high = np.quantile(sampled, [.025, .975]) if len(sampled) else (None, None)
            result[metric].update(match_minus_fixed=change[0] if np.isfinite(change[0]) else None,
                                  match_minus_fixed_lo=low, match_minus_fixed_hi=high)
    return result, locations


def compare_points(spec, body, draws, stats, match, crossings):
    target, grid = spec['selected_arm'], spec['e3_grid']
    counts, scores = read_source_scores(body, {target, *grid})
    result = {}
    for scope, count in counts.items():
        ids = sorted(count)
        values = scores[scope]
        direct = {}
        for name, arm in [('frozen_e3', spec['frozen_e3']), ('same_w_e3', spec['same_w_e3'])]:
            direct[name] = dict(arm=arm, metrics={
                metric: direct_contrast(target, arm, metric, ids, count, values, stats)
                for metric in DIRECT_METRICS})
        matrix = np.array([[[values.get((sid, arm, metric), np.nan) for metric in CORE_METRICS]
                            for arm in [target, *grid]] for sid in ids])
        if not np.isfinite(matrix).all():
            raise ValueError('Matched E3 requires complete paired PQ and fidelity on ' + scope)
        matched, _ = matched_panel(matrix, grid, draws, match, crossings)
        matched['mean_crossings_e3_w'] = matched.pop('mean_crossings_w')
        result[scope] = dict(n_sources=len(ids), n_pairs=sum(count.values()), direct=direct, matched_e3=matched)
    return result


def load_source_statistics(root, spec, files):
    for name in ('devfit32_tables_v34.py', 'matched_power_v34.py', 'e0_focus_v34.py'):
        (root / name).write_text(files[name])
    sys.path.insert(0, str(root))
    from devfit32_tables_v34 import DRAWS, SEED, draws, stats
    from matched_power_v34 import crossing_fractions, matched_fidelity
    if (DRAWS, SEED) != (spec['draws'], spec['seed']):
        raise ValueError('C3 source draws differ from the frozen selection')
    return draws, stats, matched_fidelity, crossing_fractions


def main_round2_reference(spec, files):
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as tmp:
        methods = load_source_statistics(Path(tmp), spec, files)
        panels = compare_points(spec, files['round_two_source_arm_metric.csv'], *methods)
    focus = panels['FOCUS_union']['direct']['frozen_e3']['metrics']
    result = dict(status='COMPLETE_ROUND2_E3_REFERENCE', selected_w=spec['selected_w'],
                  selected_arm=spec['selected_arm'], freeze_commit=spec['freeze_commit'],
                  c3_commit=spec['c3_commit'], c3_output=spec['c3_output'], e3_grid=spec['e3_grid'],
                  draws=spec['draws'], seed=spec['seed'],
                  n_sources=32, n_pairs=224, panels=panels,
                  focus_minus_frozen_e3={k: focus[k]['delta'] for k in CORE_METRICS})
    out = Path('round2-e3-reference')
    out.mkdir(exist_ok=True)
    temp = out / 'result.json.tmp'
    temp.write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
    temp.replace(out / 'result.json')


def main_round2_pq_support(spec, files):
    """Measure the PQ support shared by both controls before their quality scores arrive."""
    from collections import Counter

    start = monotonic()
    out = Path.cwd() / 'round2-pq-support'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        draws, _, match, crossings = load_source_statistics(root, spec, files)
        (root / 'joint_quality_v35.py').write_text(files['joint_quality_v35.py'])
        from joint_quality_v35 import joint_source_quality, joint_visqol_panel
        from e0_focus_v34 import paired_matrix

        source = files['round_two_source_arm_metric.csv']
        rows = joint_source_quality(spec, {'target.csv': source, 'round_two_source_arm_metric.csv': source},
                                    draws, match, crossings, read_source_scores)
        members = {key: {'source_id': sid} for key, sid in spec['xband_members'].items()}
        counts = Counter(spec['xband_members'].values())
        arms = [spec['selected_arm'], *(a for grid in spec['control_grids'].values() for a in grid)]
        scores = {}
        for row in csv.DictReader(io.StringIO(files['xband_pq.csv'])):
            key, arm = row['row_id'], row['arm']
            if members[key]['source_id'] != row['source_id'] or (key, arm) in scores:
                raise ValueError('Unpaired or duplicate xband PQ row')
            scores[key, arm] = {'pq': float(row['pq'])}
        pq, ids = paired_matrix(members, scores, members, arms, ['pq'], return_sources=True)
        if (len(ids), sum(counts[sid] for sid in ids)) != (8, 9):
            raise ValueError('Incomplete single-xband PQ grid')
        cube = np.concatenate((pq, np.full_like(pq, np.nan)), axis=2)
        rows.append(joint_visqol_panel('locked_single_xband', [counts[sid] for sid in ids], cube,
                                       spec, draws, match, crossings))
        if any(r['pq_draws'] != spec['draws'] or r['quality_draws'] != 0 for r in rows):
            raise ValueError('Expected paired PQ grids on all four panels')
        fields = ['scope', 'n_sources', 'n_pairs', 'target_w', 'target_pq', 'seed', 'pq_draws', 'point_both_pq',
                  'both_pq_draws', 'only_no_prompt', 'only_no_vocal', 'neither']
        fields.extend(k for k in rows[0] if k.startswith(('no_prompt_', 'no_vocal_')) and 'quality' not in k)
        stage = root / 'results'
        stage.mkdir()
        with (stage / 'pq_support.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=fields, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(rows)
        result = dict(status='COMPLETE_PAIRED_PQ_SUPPORT', n_sources=32, n_pairs=224, seed=spec['seed'],
                      draws=spec['draws'], freeze_commit=spec['freeze_commit'], c3_commit=spec['c3_commit'],
                      c3_output=spec['c3_output'], common_pq_draws={r['scope']:r['both_pq_draws'] for r in rows},
                      wall_s=monotonic()-start)
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)


def match_complete_grid(matrix, grid, metrics, counts, draws, match, crossings, *, fixed_index=None):
    """Pair a metric group only on a fully scored panel, recording its own coverage."""
    target_ready = np.isfinite(matrix[:, 0]).all(axis=1)
    control_ready = np.isfinite(matrix[:, 1:]).all(axis=(1, 2))
    complete = target_ready & control_ready
    if complete.all():
        result, locations = matched_panel(matrix, grid, draws, match, crossings, metrics, fixed_index=fixed_index)
        result['status'] = 'COMPLETE' if result['mean_crossings_w'] else 'NO_PANEL_PQ_CROSSING'
    else:
        status = 'INCOMPLETE_CONTROL_GRID' if target_ready.all() else 'INCOMPLETE_PAIRED_GRID'
        result = dict(status=status, target_pq=matrix[:, 0, 0].mean())
        locations = [None] * len(metrics)
    result['target_score_sources'] = int(target_ready.sum())
    result['control_grid_sources'] = int(control_ready.sum())
    result['complete_grid_sources'] = int(complete.sum())
    result['complete_grid_pairs'] = sum(n for n, ok in zip(counts, complete) if ok)
    return result, locations


def compare_sources(spec, files, draws, stats, match, crossings):
    target, grid = spec['selected_arm'], spec['control_grid']
    target_counts, target_values = read_source_scores(files['target.csv'], {target})
    control_counts, control_values = read_source_scores(files['round_two_source_arm_metric.csv'], {target, *grid},
                                                       require_all_panels=False)
    same_w = grid.index(spec['same_w_control'])
    spectral = (*SPECTRAL_METRICS, 'kl') if spec.get('include_kl') else SPECTRAL_METRICS
    metrics = (*CORE_METRICS, *spectral)
    panels, rows = {}, []
    for scope, count in target_counts.items():
        if any(count.get(sid) != n for sid, n in control_counts[scope].items()):
            raise ValueError('Target and control disagree on source ID or eligible variant count on ' + scope)
        ids = sorted(count)
        values = target_values[scope].copy()
        supplemental = {metric: 0 for metric in spectral}
        for key, value in control_values[scope].items():
            _, arm, metric = key
            if arm != target:
                values[key] = value
            elif metric in supplemental and np.isfinite(value) and not np.isfinite(values.get(key, np.nan)):
                values[key] = value
                supplemental[metric] += 1
        matrix = np.array([[[values.get((sid, arm, metric), np.nan) for metric in metrics]
                            for arm in [target, *grid]] for sid in ids])
        core = matrix[:, :, :len(CORE_METRICS)]
        if not np.isfinite(core[:, 0]).all():
            raise ValueError('Incomplete frozen target on ' + scope)
        counts = [count[sid] for sid in ids]
        matched, locations = match_complete_grid(core, grid, CORE_METRICS[1:], counts, draws, match, crossings)
        for j, metric in enumerate(spectral, start=len(CORE_METRICS)):
            detail, chosen = match_complete_grid(matrix[:, :, [0, j]], grid, (metric,), counts, draws, match, crossings,
                                                 fixed_index=spec.get('frozen_index'))
            delta = detail.pop(metric, dict(delta=None, conditional_lo=None, conditional_hi=None))
            if 'joint_fidelity_wins' in detail:
                detail['favorable_draws'] = detail.pop('joint_fidelity_wins')
            matched[metric] = {**delta, **detail}
            locations.extend(chosen)
        fixed = {m: direct_contrast(target, grid[same_w], m, ids, count, values, stats) for m in metrics}
        for mode, positions, summary in [
            ('same_w', [(same_w, 0., spec['selected_w'])] * (len(metrics) - 1), fixed),
            ('matched_panel_pq', locations, matched),
        ]:
            deltas = np.full((len(ids), len(positions)), np.nan)
            for k, position in enumerate(positions):
                if position is None:
                    continue
                segment, fraction, _ = position
                curve = matrix[:, 1:, k + 1]
                # The fixed-strength point can be the last control knot.
                control = curve[:, segment] if fraction == 0 else (
                    (1 - fraction) * curve[:, segment] + fraction * curve[:, segment + 1])
                deltas[:, k] = matrix[:, 0, k + 1] - control
                estimate = summary[metrics[k + 1]]['delta']
                if estimate is not None and not np.isclose(deltas[:, k].mean(), estimate, atol=1e-12, rtol=1e-12):
                    raise ValueError('Source differences do not sum to the paired panel contrast')
            primary = deltas[:, :len(CORE_METRICS) - 1]
            measured = np.isfinite(primary).all(axis=1)
            summary['evaluated_sources'] = int(measured.sum())
            summary['evaluated_pairs'] = sum(count[sid] for sid, ok in zip(ids, measured) if ok)
            summary['both_higher_sources'] = int((primary[measured] > 0).all(axis=1).sum()) if measured.any() else None
            for k, metric in enumerate(spectral, start=len(CORE_METRICS) - 1):
                observed = np.isfinite(deltas[:, k])
                summary[metric]['evaluated_sources'] = int(observed.sum())
                summary[metric]['evaluated_pairs'] = sum(n for n, ok in zip(counts, observed) if ok)
                favorable = FIDELITY_DIRECTION[metric] * deltas[observed, k] > 0
                summary[metric]['favorable_sources'] = int(favorable.sum()) if observed.any() else None
            for sid, pair in zip(ids, deltas):
                row = dict(scope=scope, source_id=sid, n_variants=count[sid], control=spec['control'],
                           comparison=mode, target_w=spec['selected_w'], panel_target_pq=matched['target_pq'])
                for k, metric in enumerate(metrics[1:]):
                    row['control_w_' + metric] = positions[k][2] if positions[k] is not None else None
                    row['delta_' + metric] = pair[k] if np.isfinite(pair[k]) else None
                rows.append(row)
        panels[scope] = dict(n_sources=len(ids), n_pairs=sum(count.values()), same_w=fixed, matched_panel_pq=matched,
                             target_sources_supplemented=supplemental)
    return panels, rows


def main_round2_source_pairs(spec, files):
    out = Path.cwd() / 'round2-source-pairs'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        methods = load_source_statistics(root, spec, files)
        panels, rows = compare_sources(spec, files, *methods)
        stage = root / 'results'
        stage.mkdir()
        with (stage / 'paired_sources.csv').open('w', newline='') as stream:
            writer = csv.DictWriter(stream, fieldnames=rows[0])
            writer.writeheader()
            writer.writerows(rows)
        focus = panels['FOCUS_union']
        measured = panels['DEV_FIT32']['same_w']
        result = dict(status='COMPLETE_ROUND2_SOURCE_PAIRS', n_sources=measured['evaluated_sources'],
                      n_pairs=measured['evaluated_pairs'], panels=panels,
                      control=spec['control'], selected_arm=spec['selected_arm'], selected_w=spec['selected_w'],
                      control_grid=spec['control_grid'], freeze_commit=spec['freeze_commit'],
                      target_release=spec['target_release'], control_release=[spec['c3_commit'], spec['c3_output']],
                      draws=spec['draws'], seed=spec['seed'], focus_both_higher_sources={
                          mode: focus[mode]['both_higher_sources'] for mode in ('same_w', 'matched_panel_pq')})
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)


def released_spectral_subset(common, score):
    """Retain C3's matched result on the songs that have its entire spectral grid."""
    row = dict(common, comparison='matched_available_sources_pq', metric=score['metric'], unit=score['unit'],
               status=score['status'], k4_status=score['k4_status'], source_ids=score['source_ids'],
               mean_crossings=score['mean_crossings'], measurement_source='matched_lsd_visqol.csv')
    for name in ('n_sources', 'n_pairs', 'draws', 'supported_draws', 'favorable_draws'):
        row[name] = int(score[name]) if score[name] else None
    row['missing_crossings'] = int(score['missing_draws'])
    for name, column in [('target_panel_pq', 'target_pq'), ('delta', 'delta'),
                         ('lo', 'conditional_lo'), ('hi', 'conditional_hi')]:
        row[name] = float(score[column]) if score[column] else None
    return row


def paired_panel_fad(score, scope, spec):
    data = dict(status='NOT_RELEASED', n_sources=None, n_pairs=None, draws=0, delta=None, lo=None, hi=None)
    if score is None:
        return data
    data.update(status=score['status'], n_sources=int(score['n_sources']), n_pairs=int(score['n_pairs']),
                draws=int(score['draws']))
    if score['status'] == 'COMPLETE':
        values = [float(score[k]) for k in ('mean', 'lo', 'hi')]
        if (not np.isfinite(values).all() or int(score['seed']) != spec['seed']
                or data['draws'] != spec['draws'] or (data['n_sources'], data['n_pairs']) != PANEL_SIZES[scope]):
            raise ValueError('Incomplete paired FAD distribution for ' + scope)
        data.update(delta=values[0], lo=values[1], hi=values[2])
    return data


def quality_profile_rows(spec, files, panels, source_rows):
    """Keep per-source spectral contrasts and whole-panel FAD in their measured comparison modes."""
    scope_root = {(r['scope'], r['comparison']): r for r in source_rows}
    def released(name):
        return csv.DictReader(io.StringIO(files.get(name, '')))

    arm, ref = spec['selected_arm'], spec['same_w_control']
    family = ref.rsplit('_w', 1)[0]
    matching = {(r['scope'], r['metric']): r for r in released('matched_lsd_visqol.csv')
                if r['arm'] == arm and r['reference'] == family}
    fad = {r['scope']: r for r in released('fad32.csv') if r['arm'] == arm and r['reference'] == ref}
    fad_k4 = {r['scope']: r['k4_status'] for r in released('frozen_ablation_fad_k4.csv')
              if r['arm'] == arm and r['reference'] == ref}
    output = []
    for scope, panel in panels.items():
        common = dict(scope=scope, control=spec['control'], target_w=spec['selected_w'],
                      target_panel_pq=panel['matched_panel_pq']['target_pq'],
                      target_sources=panel['n_sources'], target_pairs=panel['n_pairs'], seed=spec['seed'],
                      control_w=None, n_sources=None, n_pairs=None, evaluated_sources=None, favorable_sources=None,
                      delta=None, lo=None, hi=None, draws=0, supported_draws=None, missing_crossings=None,
                      favorable_draws=None, k4_status=None)
        for mode in ('same_w', 'matched_panel_pq'):
            matched = mode == 'matched_panel_pq'
            for metric, unit in [('kl', 'raw_KL'), ('lsd', 'dB'), ('visqol', 'MOS-LQO')]:
                value = panel[mode][metric]
                row = dict(common, comparison=mode, metric=metric, unit=unit, status=value['status'],
                           control_w=scope_root[scope, mode]['control_w_' + metric], delta=value['delta'],
                           lo=value['conditional_lo' if matched else 'lo'], hi=value['conditional_hi' if matched else 'hi'],
                           n_sources=value['complete_grid_sources' if matched else 'n_sources'],
                           n_pairs=value['complete_grid_pairs' if matched else 'n_pairs'],
                           evaluated_sources=value['evaluated_sources'], favorable_sources=value['favorable_sources'])
                if matched:
                    published = matching.get((scope, metric), {})
                    row.update(draws=value.get('draws', 0), supported_draws=value.get('supported_draws'),
                               missing_crossings=value.get('missing_crossings'), favorable_draws=value.get('favorable_draws'),
                               match_minus_fixed=value.get('match_minus_fixed'),
                               match_minus_fixed_lo=value.get('match_minus_fixed_lo'),
                               match_minus_fixed_hi=value.get('match_minus_fixed_hi'),
                               k4_status=published.get('k4_status') if published.get('coverage') == 'FULL' else None)
                    if published.get('coverage') == 'PARTIAL':
                        output.append(released_spectral_subset(common, published))
                elif value['status'] == 'COMPLETE':
                    row['draws'] = spec['draws']
                output.append(row)

        row = dict(common, comparison='same_w', metric='fad_clap', unit='FAD-CLAP', control_w=spec['selected_w'],
                   status='NOT_RELEASED', k4_status=fad_k4.get(scope))
        row.update(paired_panel_fad(fad.get(scope), scope, spec))
        output.append(row)
    return output


def main_round2_quality(spec, files):
    start = monotonic()
    out = Path.cwd() / 'round2-quality'
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root = Path(tmp)
        methods = load_source_statistics(root, spec, files)
        stage = root / 'results'
        stage.mkdir()
        tables = {}
        result = dict(status='COMPLETE_PAIRED_QUALITY_PROFILE', selected_w=spec['selected_w'],
                      freeze_commit=spec['freeze_commit'], target_release=spec['target_release'],
                      control_release=[spec['c3_commit'], spec['c3_output']], draws=spec['draws'], seed=spec['seed'])
        if 'fast_release' in spec:
            result['fast_release'] = spec['fast_release']
        draws, _, match, crossings = methods
        shared_visqol = []
        if not spec.get('off_only'):
            (root / 'joint_quality_v35.py').write_text(files['joint_quality_v35.py'])
            from joint_quality_v35 import joint_source_quality
        if 'off_arms' in spec:
            (root / 'quality_off_v35.py').write_text(files['quality_off_v35.py'])
            from quality_off_v35 import off_quality_tables
            activation, sources = off_quality_tables(spec, files, methods[0], read_source_scores, paired_panel_fad)
            tables.update({'off_quality.csv': activation, 'off_quality_sources.csv': sources})
            result['focus_off_quality'] = {r['system']: {k: r.get(k) for k in ('n_sources', 'visqol_up',
                                          'up_lower_pq', 'up_preserved_pq')} for r in activation if r['scope'] == 'FOCUS_union'}
        if spec.get('off_only'):
            result.update(status='COMPLETE_FROZEN_OFF_QUALITY', n_sources=32, n_pairs=224)
        elif not spec.get('xband_only'):
            shared_visqol.extend(joint_source_quality(spec, files, draws, match, crossings, read_source_scores))
            focus_joint = next(r for r in shared_visqol if r['scope'] == 'FOCUS_union')
            result['focus_joint_visqol'] = {k: focus_joint[k] for k in ('status', 'both_pq_draws', 'quality_draws',
                                                                        'wins_against_both', 'delta_visqol')}
            quality, songs = [], []
            for control, grid in spec['control_grids'].items():
                one = dict(spec, control=control, control_grid=grid, same_w_control=grid[spec['frozen_index']])
                panels, rows = compare_sources(one, files, *methods)
                quality.extend(quality_profile_rows(one, files, panels, rows))
                songs.extend(rows)
            tables.update({'panel_quality.csv': quality, 'paired_sources.csv': songs})
            focus = [r for r in quality if r['scope'] == 'FOCUS_union' and r['comparison'] == 'matched_panel_pq']
            result.update(n_sources=32, n_pairs=224, n_profile_rows=len(quality), n_source_rows=len(songs))
            for field, name in [('delta', 'focus_matched_quality'), ('match_minus_fixed', 'focus_quality_pq_adjustment')]:
                result[name] = {c: {r['metric']: r[field] for r in focus if r['control'] == c} for c in spec['control_grids']}
        if 'xband_members' in spec:
            result['xband_control_release'] = spec['xband_control_release']
            result['panel_source_available'] = spec['panel_source_available']
            script_dir = root / 'scripts/lanes/c2'
            script_dir.mkdir(parents=True)
            for name, body in files.items():
                if name.startswith('scripts/lanes/c2/'):
                    (root / name).write_text(body)
            sys.path.insert(0, str(script_dir))
            from xband_quality_v35 import xband_quality_tables
            components, joint, shared_band = xband_quality_tables(spec, files, draws, match, crossings, read_source_scores)
            shared_visqol.append(shared_band)
            tables.update({'xband_quality.csv': components, 'xband_joint.csv': joint})
            result['focus_xband_kl'] = {r['control']: r.get('xband_contribution') for r in components
                                      if (r['scope'], r['metric'], r['comparison']) == ('FOCUS_union', 'kl', 'matched_pq')}
            if spec.get('xband_only'):
                result.update(status='COMPLETE_XBAND_QUALITY_PROFILE')
                if spec['panel_source_available']:
                    result.update(n_sources=28, n_pairs=140)
                else:
                    result.update(n_sources=shared_band['n_sources'], n_pairs=shared_band['n_pairs'])
        if shared_visqol:
            tables['joint_visqol.csv'] = shared_visqol
        for name, table in tables.items():
            with (stage / name).open('w', newline='') as stream:
                writer = csv.DictWriter(stream, fieldnames=list(dict.fromkeys(key for row in table for key in row)))
                writer.writeheader()
                writer.writerows(table)
        result['wall_s'] = monotonic() - start
        (stage / 'result.json').write_text(json.dumps(result, indent=2, allow_nan=False) + '\n')
        stage.rename(out)

main_round2_pq_support(SPEC,FILES)
