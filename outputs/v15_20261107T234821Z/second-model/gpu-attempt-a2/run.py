"""Private WS4 inference template. Metrics stay on the locked local CPU path."""
import base64
import datetime as dt
import hashlib
import importlib.metadata
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import signal
import subprocess
import sys
import time
import types
import zipfile

BUNDLE = 'UEsDBBQAAAAIAAVEaF1EusHUAhEAAO08AAAJAAAAc3BlYy5qc29ulVvbbl05cn3vrzD8mmmrqsjixW/BoBEkCGYGiRsJEgQCL0VLiVsydHHPYDD/nsWzbR0FHfPs/WC5W6dch2vXbS2S+68/vHnz9vmpvX3/5q2QhB+Zf6T0gfi9k/dM7xw5yvJ3RO+J3v5uGrcba//z+f727un6+eHT/Hc3T0+fH99fXd08f/x4e/dxlGbv2v3VPz0/fraHfza7+vvP958+3V892OP9py921UKqPdHoPTfq2XUZviTnWmX1QfwIgYoGvvr8l6f7h3Zz/ct9t0/v6u3db1bweFNEw1xEzj2XEQePIWTBNZexdlV2Jai6LIlTD6H6HkcT14Mmjtp4sFrqMWyub+8+Pz9dF3zp7Rd75d2zk6ypaiTy1VzyuScmpdp8HZEtFlcDvkkcc0rZj5QbNwq5CT5Km/eH+18f4e0/8d9v3vz19HN+Z5/fwBQpRLnu9lFO1qfPHu+fH5pd/x+T86ff1nla9bR4bELu+uH57qo899v7q9dOr05W78an0s4eNrxnnI29FurdAELw90jMPvtEGooN9iKtFuDSbsN69H2YeF+8b42p1vH25Phvv/v/ESbHKc7F8HcRnkwOITw73YWQSUy0VEnD+Qo01mKsqSRpIXsOLZIrWpVyL2l0mBeq7Fs1iTn6tkTIyDRPyxhuJkcQvnK6C6Eio51wHSXYSNEMJZZSrM6nEqkDbjBXuZfYo5uIQyqNmuMch0OslwhFxHm3jOFmcgThK6e7EHrtSWuNXIrvCBX5zKll1HJGtSeuqHQUd0SaulGGa354NtRnbDnX5tYInbtUh5vJIYRnp7sQ1tCLs5iGNe2jVsdmJXOIlhCyKqN456gPbcXP/oXguagV32GoxSBrhD6QpLkY912EJ5NDCM9OdyFMHuWE+CXxlH12DiAD+o3TFpsPJhm1xy0nh86aVLsKBd9yG2zZk11AGDFDLiCcJscQvjjd12m09IAxRC52qeodSSXWmgbVRCZcWh7VOglmUiwZc0RrVFFDfx1c1wiTYL7NxfjvIjyZHEJ4droLIZaJLLRRS0IQqaGVUKrSmuekGMM51Szda7CgHUMXMwNjxXxGY0L/XU8LR9E5XsZwMzmC8JXTffPQkjprHX2DRtXmKWJgSC/IT2fM0RPICyYjMtnQT5nDQMcBDwlttEZrhOx9WrbSk8UhfC8u9wWwcC4MMhNbREd1WkRycGMg1dEoM/UiKWTByFduHj3HHOqvVxQD9boeFU6QAetRsZkcAnh2uguhoO+j6jDZ0B2z4E8NVn1Qi9aDr92sgcM0JZ+iE5/J1FPAR8ogeOsidPNhrYtwMzmG8MXpvnGfu5+LjSOiz5TImALcxGsiKiV7N2IW/MoVlKV0I/TQGMAISmqdLox7h9Vsj/v7RXgyOYTw7HTfqCigoG0Us4zmMSAVWgSPz0YoxxZGQ7WhOA1kW7O0IbP8ovbOufYQ15TNBaac11l6MjmE8Ox0F8KC4c3oG2gjRpo01+IF3CUwd9AciBgCozFxQVoOSGCHXLYUdZSMAXKhzYD8ObfO0pPJIYRnp7sQRnSLpBInvw5NJQhcsARUI1oKBqNW6vMXBcyHQmoJ3CZXodS8Q8auEYI+xLhGeDI5hPDsdGenQcW1BKkQ+8gEHlpRklQyWhYggJIihyV1RbdNzRwBHFEqxOg22ekSIVoSpbAkpZvJEYSvnO4jpdaTRSjgCM3LkImmMjiClYo6zIUEkQTSRjzq3APwYK3NgjHYnDYQoDVCTy7Jsg43k0MIz053IXRJqcSRVdAdwVYYwwaaz6AOIZgw0MfcAjBIjJZqxfAImRTyHlKqZcfrOsRiotdLCGFyEOE3p/ukU/MlhcoZ094jCQvUZYka2HNh0G0bo7sMycTaGF0I0hA6crLw3CrHcAFhIJXltNhMjiF8cbovhmaGqkoMNgMJbzVDAdbYJlbjVJCPJRMXiCfoKOuCQFeMEmjFyIPW0glTNW0E6/t1eDI5hPDsdJ+wMC6KgUCWOULcEgFXw4DvPRWBeqpcYwFfda47iaVSqICL32X1Smv5qyS0bqUniyP4zi73cW5XMAh8Z2hbF31upiO4hh8IGyFGEX8ME7D0uUuDnprNFQjECpkVL2hfpahpnaKbyTGAL053IbQUQmkY+FDzCAsoDCZ58B2PiaGPZHSoXJ9GZEGTTmxUWzAHagg1iSq9gDBpXBOazeQYwhenuxAODogKiMuMDn5ktMyQIoHRgIV2R4gcoqZjklHt0oJKHpRyAa2hcSFFOUBfLotwMzmE8Ox0n3TKqDuqNfvhoRtSRZxq6IoBDx4O+ZcjGk8lBDgIarG36IdLTWtzOZZ1I8X80UjrGJ5MDiE8O92XpYSSAgAvwMCAF079s8+twiS55VFUQedKxSMo4OSCPlto6scK6b8e94q2nuO6Dk8mhxCene5DiGBACxX8aeKQkaFKTKAwAWnqOoKLDluVZ/qD9ZhHn6YCDgDSAz673r9QTZ79OktPJocQnp3uG/fhJCJi7xD2okjB3mMO0Y1kgdwEDByjVWGB/M8mAeGGZISkjOA8FxBmlgu99GRyDOGL03116KAhIBc6uGc3UJmmhj7aESFC2fksKFTQm5jAShN0ItfqhHMyH9VB1i0RgkVQWCM8mRxCeHa6C2EOHvLIQ9MrWg76DWPhwZWBQhx+8tWREpi5QP5jKqJmVQPajUjQAk25RBjIZ10CPFkcwXd2uQtewPJdCB7KIrCMVliMTc07YudrxohntBbwuAGJ74LNPdRQnM9hFDDvC/BAHnlJZzaTYwBfnO4rwuSqRzSK+NBBNntRZ71CVjjoBszJ6vBRqSCCoKWBskIvMQRo0B6GXUDoQYrWe1CbySGEZ6c7x30sTqsmZGixGGIb4JyGnJ0nFrmA0kWMiKA6GCStVDwFcBrrGIcV6mqNEMkR8rKRbiaHEJ6d7tuhwTT0k6rlHLuGHOYH0tE4C5jqaEhPqmHM0wtIRxVPfj6SXHsPARJqjTDlIGt1v5kcQnh2uq8OG8UUegaTRYKm3p1T0NTuMQaigYtqlmgGXREzQsqSfOvJJe+7QlSsD2SwGAyuSwhhchDhN6f7hEUUaNwcGCOcG+ZgRUcxZKTrkA0ZJCAIM9UpruKokiEjQcp10htY9SXCuUsn6938zeQIwldOd+5fGBpLGELVeyk1R8eVLXq2IXO3Bk1onkxAkaUhM1k9uu/wYKjoNu0Swii0PpDZTI4hfHG6L0uL1zp6SiMhZugukbD0KmZI1jgcS4BGdJ0FHFxLZweVBduYahJ3YVpEkB5d99LN5BDCs9N94x4DoXEHJmh5MBsX5tlgBvvMhmEfA3ERdE3kLEPp995bA3crCDvP46clwkQhxvXB6GZyBOErp/vm4ShExUEacjbw0AohVWwe9SJNyWPC5xpdVh/wUS3clV1AU22xzdxey995YUXXdbiZHEJ4drpvWsxz3ZZKCQQVL7m7IEIYIQIFGGqsIIGtnYLbJTYgLWA+Mliy5nJBOiXx4LTLLN1MDiE8O9038VPtkENQ9o1cF9+yamRoeejEDL2b0ySjbc73zt4hPdPoTgCuug6yvkYIQ1pPi83kEMKz030IQbltYpqqEoQGTVIdEBfEUyF3S4a+xzTMPgXXGxnoN3nxCGwJKa0nfvIu6Xq3ezM5hPDsdN+5GnpJ5ILlFnDSApmRrM5TqOAHlL5lba5VMpcx6IszLcmVyd/QTTX79RYGeIG69TWazeQYwhen+06dMBrQQwJXb2Uim/1FqCOYQ50H1/YDmtdLK6lVmHqB6p8sDhQc/+4CwpRprZ02k2MIX5zuO3WCPkJk0DMxL+Lc+83pdCsIDODUNHNz6LAYs8lKKQDZEG1IjXq6l7LeaEt68QrGZnIIoR67goF4pVDMzdtqJXXrXF3geXgxxRH5RIM9O/ACXzAhkdKDWISJM5hqX28H4/nkCxN/MzmG8MXpLoQ9Te4poDO5o3cmhWaAhvIYGBDAJtKSJ+mcoAVHKpUEcmNUkPUWes8XsjRk5y50mpPJIYRnp/t46emq4bzHRQkhJNdiCKMjPuablBSaB1GFPG6eM4jAPNxo8+gN2UtoqGuEMeuFbajN5BDCs9N9vZSps6KgsuuUp67t1Gd82Oa1xIHGqfPaMddESN0m+BG8qaqA0PkLrC0zyYVeejI5hPDsdB8vpWqae5lHLs1HEJc2EMoCbdRcxWysNQJYgaTyo/ZKvRrFws2cI03rbShM5pzX+zSbyRGEr5zu66V0qrycXXRiHkM9+Qx5xKKRsohEhHTezGjB+4LktAHmI1Fa76WndafJs2mFZR1uJocQnp3uU8AgbL54N+b1A8iLopAMrKMTyjn0ecYzAoQjRjyEfgkKGWkOajEEC8GvpwUeG5TXOoYnk2MIX5zu2w4WCQk0ExxluIDUC0EqC1IX5AglWBjjPs7pYRjzQVJMicF9kKcZMma9E5Vh7dbHMpvJIYRnp/vue415NS+pN84IZeUWIByqoI9WlBkNtFgS+LR5xQtZiuHPyF+GxiC29T5NTpDKso7hyeQYwhen++Zhhq6fNyzCvDCEGWENnWWExD1CVnTIqZwr14yQIm0RRAWPQ3omQ9qOZR2ixpNb7wh/NTmA8LXTfTGsUBEAmWWeL0VMDLBvqg2dVQ2KapQqHciydPx/nbfBq7jmRQoG/nqvTQhEwi3vKHw1OYTw7HTfXSFIW3HkcmmY5XWOvqqhh9K8zTcranA836xo1mgefneP8IXhOtQHAC73aWQW6nYK9r2J/9XkGMIXp/t2opwV8E5DVWVMOvw1d1xZJuRRJcYcoTc0VwLjQTVymDZ4JH3QCOtbGCIUxS13Mb6aHEH4yum+XhpawXohAQmdxSvaaInzvnebb8V0Y7SeUZwXLeC72uuYQ6IIKJDCx5LTgKB7vzX272bpZnII4dnpvn2aPpFlFvBqURAaatAXrRNxjBXzYV4mhWCKmBqQg8YWmbL3w4uBAS2nBepFlre9TgZH0L043MdIZy9JCEtuVnj4YjWAjg1uTqDp53sUTh16c+4ozJhLLKGiENtQhXBc5ifyXnUZvM3iALpXLveVHwZ6bqjZ4CK6SSfJaB803+wroAwttuwwPkRqxmy04RuGP2nw3JOl9aDHg/a8VIWbxQF4r1zuY2qY6a1GkGwxqHWa0imCsVnHzC8ZdAUyKTXWeT0BnabnnMAFQbsjvjl9u4mIn/81v+Ntu+92fVMeb2y+gbjhfVu29zJrebSv71h+/sspMz3xzPkyX15UEwPBr/MtDi4eU8sgbvCAocEhP3XM81usUCWr8yOBNH6F9c3/9tdX39k1p+YF9GRedkblVXCVWDP+x8/AGSYeHFMHcUFuliJpCsKpyDBRTk3lFLW3j/bJ2tPt/d0Z0OfydDO/5P75CY/z8eoL6/V8q5WZ4gdxPgn/x9Wjtfu7/uMJ8NWLk3f//Xh/923hr3eQuIEfDh0JiTXUB/Q5ZFlQRYGh37vh3OmySFHX5g3n4ofMY4lQMgbEebn2Z2vP85uuH7A8++2i+307rfjq3/7VX//07z/9/ucP//jHP1z/yx9//vDT9T/86ed3v/Tfrg/Y+nwv0ealDl/bvHtL6vBgIdFKIUMrK3PfAIkyz3tclI5ny4gkyr2+epy/2NPDbXtEin65bXN5b3//p5/flPFkD28aAvj1WW+289m9svzDl9t+Wz7Y46fyYSuZtzfloV8/3f5i9zOvT498Zh40FG0uyp+vC9KilSeDoZ+1Ms2vb1Bn05Lf6VfDh4+3d9cfYffqsxS3T3999NetfH75RN5t7u/s1+un57vbu4/45SifHu2Hv/3wv1BLAwQUAAAACAAFRGhduIlEG3EEAABcCwAAFAAAAGFwb2xsby9iYXNlX21vZGVsLnB5hVZhb6Q2EP2+v2JEVAmuLMlu1PSEhNS0varX5qKTmm+ryOeAWayATW2z2aTqf+/Y7IJht3erSAH7zcybNzM2FxcXiwu47UwlVQp/Ug53HBd+pYalsL5ar5ZXN8vVj7C+Tq/ep9dr3Luj2nwouJFKp/C5ZlQz0Mz46x7qgTe9p/Xy6ofl+gZW79Orm3SNnjA0b1qpDKBNXk1eEiGAahBisSiVbKDqtlsutiXNGam6JzhgP78+WPQnWbD69+7pE99ztFgUrATSCf13x9gbI0aS6yLcR+kC8BcEwb1UDa35GxKvaMtAlvBl/wUjw+aJmryKQZC8oiIGg/QfEzRxpryEfSIK3kCWwap3Z3+KmU4J3FPMOQxXMeDfchU5CKsnhuszhgPZcLDR7BR3yK2lhU2Ktq2SreJYLFIzsTVVuI+hzptDpjtad0xbJBpABlyYcJ84hpvl6jGC7yz4mNkEPYb2g/RqZXBwMmDQoGAF2eNWX703pqQOh337q7k24YmzTWqJTIDfw+YUhijcQLawnBJ9jCfGhXltWdaTKGtJzfV6BESJkShAwXY8Z9EJ+02SJDGk4En0aJOdV+GIX8wqk9dUa/gZ58H1YyhEgg9dzeKzfRqjbStJp+osqIxpdXp5ueUGuzvJZXP5R6dbpu4Yu7xtZV3LIIaWt9hKAhuabrOAdgWXSyOX7iE41Ny1PuGCG0JCzeoyBk2btmZEoZox9oDr7GwVjSXWHUYKo2SwG7WxHhLieUBBvLcZ7uDctZp7WgycSqleqCoOlN5RtdX4793zi33yuCjK8Ty5l+ajDdIwYVjxQSmpRlde/N5ddDIoJ7R765+0oYbnDcPjrhj8YZsUxO4wUvDc2CycpGFjy4Wyo1OkJbDmdt+L5gBuEVN2L8nox1Oxa4vjKgL/+XfYQFXgOYYd6jUPk3DDGh160ewP57QvPHHhAmv4PIXMAm6eN6t16jp5d4Z40kNDzyKawpKZPuFoHM11d1tf09oe5uSYaeil3DvNpSiJVDjYpvpal7g7ITneAltmFsOWdTGcQ5b69Bj6RsiGtqSWOTKXIgvytsOxe2F8WxlNpKhfs98oHszjiQKAt6fBSrX24oKSiwJMxXohgOIbFyiEMPYsA26SxawG/aGR2RxCS2UT9OuCNizwTsaLM/jgFyl25IHqe2aCWdWODdkbhHMpv1Hinsm44DM5LbUbSobHtb1S3Uh6pTrUqH11FSG11VLgVW6v97a2ieGwQ6eZlepQNjwDT3Tqy+rYTQo6ypX1U99nTAg+2VVCpjfEmFSPRyH9zKP4jHcr2Yge13y0X6rbAr98sINojTmVUo9i2LdjGtF0GfWWpcHyMLJjSqO5Dh7PptwreQAdLjtyfMd8T8UewG09QZ5hP8q9CRwvR2Kaht8CDjr2wUzOWTPgh9RHAbn9ZLRT4oAuQRCMFdqO0JMbHl5ybIgnhgek+0hTtmOGwRo+yDwyrjyT03fCySvaKae/KtnVxdGTBVkmii394bXRXWtNo///ffUfUEsDBBQAAAAIAAVEaF3rB3Br2woAAAAwAAAQAAAAYXBvbGxvL2Fwb2xsby5wee1aX2/byBF/96dYuChAyjRtKddeKkAP52tzCJIIucRNHwSBWIsriTBF8kjKjl30u3f2/+ySkuggBa5F9SJyd3ZmduY3s7O7zHZVWbekLevV9ixDL3FRENqQovBb4/W+WLVZWdCcE7zR/cV+Vz2JIdXZui53JL6jDUt2ZcpyomhuoOUDbzg7W+W0acinD5/nZb0LgC2073MWTs8I/FK2JkmSFVmbJEHD8nVE0mzHigbkRmRTl/uqmY0VMf81+4rVQRibQaHpsjTAJ35k2WbbkhnMLP5Ia7pjLQyUkysL1gRGThi6I6VUGCkf3E4mesbs8k9nZgLrsn6kdar0z4pq3yKN/yBbSJM9sykJbiIyj8itlakagKugi5strZjpBeMxMOic/NFVbkauzwyRGJis85K2hk3NBCMuDw2MyOWYS48FMTKeZFGAjzQHxW+kAFE3v9VtgHriqnwMJmG8Y7QILicRuWesAqPObus9C8mFsVdoFa1Zu68LJCxunyqW0EYyDrHWwkogHnnTdI/lPMZSf4OxL/MOwM7Pz8X/J9asaM5SAkSx0/ONEOTSpGkHgJHbqB+Kz6wuj2CxadPfK4RHLoRd/C6mk+UgDLv4U/49CeI5ubryYW3VMbGk+SmdLsdLP2YU4ANX/KU3XEAcoL4vmt/2jD0zeAnJlTcsfqC1T4XDIBYRdDTkREgcigHAQjcAtACuYk94HIk8TYy85oZTCaDYAeAOhdRtTYtG0pDHrN2Sumxp/USqssnUusF2dyxNs2JzMuSkYhxgEdlmacoK9QLLTbJlNJ29jki7ZS2dja/hF4HIIi0f9ZuZKHHNm9ZlNbuOI0LblhVcLdu0ovuG5jJfHV1h3Pixqhq/8ReXCM0BqPAbIFfPyR2iW3nA9xKI6UOv/Ieo5AsvWdcM4FasnngQg9c+/s1bCIWdYJh8QEFd1ewSkuJqn9OWae8Zl9mssSqbhEuBIMwK8QTcBO+ED0/kyARGBl4eqtkmayBpJXf79Rqseq5ZnUeGa8hVAd0A7ScGa+nnVpG+wS4X1++guNvgEktEAJF8OJ43PUCoQNaVjgeVsG+I0ggC7K/wVO7boJrZHm8ILmh+LouHcerLiDrQGznAGr2CnBCRu4w2szc0b3ylQAGe5TsSDjKM/IDo8HcFfHj/UXL/LCDbZjQPDtkr6ka0/ztlCNsweu1rNoz95+z93xGmD/3CzjSTQ7ZEOv0w0HwiW/qBJgoPm7RUUI5jviqhZDEaEVUwQP1QbFhw3QVJRCbhYtpxNU9Uk3BJrjoDQhF1QkCS+SrwP3chEtTwNL+6mhhqWCR4JutTTeYpWwuqhU4H+riTlwwjaAiA8cjLDFguymByDDScGtOR07R0dR8sdPtyNBHzNBqjaXTN3ZvvOlpJCbr92yX4BUA3l8s13wCNpqmPs4isGYXRgBSwlFMXqg4itJqSOI7xtHhRqCj6SjDVhao+TYxdPw890Oykxxy04PIPuUsmdfW+gEHLPpPL6kq9u1Q1e2A17G6bbFMY5/BdbyK2wUFRxbShdU2fgoXA6TIM47YM9ERS9pCtWCi2ObaRv4WHzJAUbMNLUiUrz6rAo3DNA0jlERwRblxeLGKdcSSOOVl4yLZGRok9YXwzMmZF9e01Lz/71B8Z8zrUFmoIkViwUc5BDc6DCJ6NrHuYi9GT8LzFCL2N+kA6mS5fCNJbYcvTEJzeDkAgJvofB+Dtfw8GnTQ5cL8sYac2chYe0JB0j3xMt6n0UN2HqwdeHOJ3XnmqA5Qw7OyZvWINF3OvxFHQ7tZI/jUi7yLyxS5DVZ61gdSgr3Dgxz1qgb+xWzUvxpBZjuwQrQ48vs0Goy/ef7WIeXeS+B0KS1v6m/LsTSzPhZK0bJOqhn3uqk0MXSCUgfCFt82+3DcBwPxdT9sX7z2V9XxSzXo2IQCYJlGbT7TtOGHGHuX9JnAldr886jMMzDBU7Ac+Cx5NAkrWahvYHUbkWQ+E6jZQtPFquy/ug4kEwrhHlHq48AvjAOye5fuA8+Yp47l7VCEJIxIIe4OJndMJXlP/tGr51gFK6wHHypALVltaFCw3Bwzm/Z7V8D/70RwJyPLbPxNwZA4++7OCRbzrF5dIagAE8mHYrjRbkwLQL1utsnYc6NvZb9n9CLZI1rEG1HpUBOYskA0Q5yLTqxNRO2LIXkr89FbvG4b2a+37cfwSfnJv93IFfKGZo8AwdpaMAdD+c67Tnvu/176v1wbWAQdSL3euWq9xLKNYdxHhZdMFL2OnlyhvXIyXfvaUBciFGqKv4d7+fPPSXDkwNwLnwRnxLi9X900H3m5K74c4PzTRIFf6qMVzGCR+/zIGifh2JCp4ID9oJCqI3Hyes3YISHTNDEu/RUkHF4JdDzJcRCBeqO6HN4/ujhYpFPc8Fsz1hM8g6rB0LxHsvYEHaVcUFJBKEg+aLks1Y/kXvvgmzewMCj6nng0Caj+0T+AXAEUKm6LdzrQJC0kZehS4Ybdv+fnaq2gSoUOkm9GtLBKFrNDlocuvRGctbfvAiugdAvToDdejjrSOWnheunon4qsCvDtwM6lyUtArcKRMKMtgZ2Pk9Oiyu88RTi2K68+fqjLPy8B86NAXJw6g0BVVU0/BNa3NJgBJrwVBzevJ6ROT40XTsYurhu6qHDa1UGPPmvpQNm5qbs3au2zICoEf2HfWUJ7z16srwu/aOhfUdZYys1eVdBOXBjypItshgtVpPDQNuPwqe3a8zop1aY4qStq+moScAKPp9bVAZOOg9TFL262eo1GLjP/sz1BgS1MvzNDl6Me/HCKMaVWxQp3469lfkqKKm7266bDE/t29wCGIylnRIbUnobXR23ZHiIGfYW/mcr2VWf191rTBYolOXsqaZGALIo/iEZ+e4vRmrid45CrHqrXIlqPJxfAqj3Rudjq8+nL8ODy2dvr2kKl9sXQskFgLiDDrmzwM1LOXS6WvScefrO2UOiPdcygo8fXR93CZyo2n3YYn8gKHHXBcd1l2XfnDS6p/V8wvsA/wTh2G/oaMQCt6U7FVIvSWx2Huyu6s2SuIwUKm3UOLNueGrnnW6puq+CFjj3zNQixCeErW63am8xPsncoqgcSwabczlH77Pn8wP1XvSIG8+kxki8l64rxYKqFOiyO17iVQWoAeX+UnEmgO+ztlDzEXFEW4R9+I93RX5SOr3S5ZVaRfCf4qaCjG223WaG3432IaaX5T/XDRxd/SDRSku44Uw1hXCTf/4PVB3zAxJz3ODozpXQOLsvpYjuf/cd9XQeiMehxqYeNDsox5jZ7q/lO4CwmvGc35DS7WkR/TR9Zkcbajmz6a8PCcjbMuZj1hfdDdSksKMYR79PWuLcK6FVhn5pHLHRXgKuewr21NVyDy1JboFGtTbHp5wCuBUcHBmdA8e6b8YJXw5fyubFuIW7a674jVd1Sd1WgI8FdlAeZMnKTC7bvoTAr8ItAQdefLuzgIIsUgLzeugyCcgMRB6LJzbOLNx6mBbuYgI0DK4kWyYwd8Be71dqHSW697o4bull+cyzuqO6ueRaAHFY+e72A8VijZsqbtSbQvyoyf3rqn/twZSpBwbeisPpO+pdr9whLrdSQFfXoL7K91shFvPK30Tc1CVzc6ADP1kKTLxMJpKb/DMkm+caVUYvSSrSyp8INtdmxPqWG5Ya38kD6h9abxP/KxPWCIf54XCdrgnU/J5F++CDvg7N9QSwECFAMUAAAACAAFRGhdRLrB1AIRAADtPAAACQAAAAAAAAAAAAAApIEAAAAAc3BlYy5qc29uUEsBAhQDFAAAAAgABURoXbiJRBtxBAAAXAsAABQAAAAAAAAAAAAAAIABKREAAGFwb2xsby9iYXNlX21vZGVsLnB5UEsBAhQDFAAAAAgABURoXesHcGvbCgAAADAAABAAAAAAAAAAAAAAAIABzBUAAGFwb2xsby9hcG9sbG8ucHlQSwUGAAAAAAMAAwC3AAAA1SAAAAAA'
BUNDLE_SHA = '3719f8f7b83a125c951ee034bcf8355a17ebc9584cab5b480a8a8bd7fba5f74c'
START = time.monotonic()
WORK = Path.cwd()
DEST = WORK/'sc203-v15-apollo-t4'
TEMP = WORK.parent/'temp/sc203-v15-apollo'
HARD_SECONDS = 2700
os.environ['PYTORCH_CUDA_ALLOC_CONF'] = 'expandable_segments:True'


def now():return dt.datetime.now(dt.timezone.utc).isoformat()
def sha(path):
    with Path(path).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(path,value):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('x') as f:json.dump(value,f,ensure_ascii=False,allow_nan=False,indent=2)
def safe(message):
    message = str(message)
    for path in [WORK.parent/'input',TEMP,WORK,Path.home()]:message=message.replace(str(path),'<RUNTIME>')
    message = re.sub(r'https?://\S+\?\S+','<SIGNED_URL>',message)
    return re.sub(r'(?<![\w:/])/(?:[\w.\-]+/)+[\w./\-]*','<RUNTIME_PATH>',message)


def worker():
    import numpy as np
    import requests
    import soundfile as sf
    import torch
    assert torch.cuda.is_available()
    count = torch.cuda.device_count()
    names = [torch.cuda.get_device_name(i) for i in range(count)]
    assert 1 <= count <= 2 and all('T4' in name for name in names)
    torch.set_num_threads(2);torch.manual_seed(15007)
    torch.backends.cuda.matmul.allow_tf32=False
    torch.backends.cudnn.allow_tf32=False
    torch.backends.cudnn.benchmark=False
    payload = base64.b64decode(BUNDLE)
    assert hashlib.sha256(payload).hexdigest()==BUNDLE_SHA
    code = TEMP/'code';code.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        assert all((code/n).resolve().is_relative_to(code) for n in z.namelist())
        z.extractall(code)
    spec = json.loads((code/'spec.json').read_text())
    for name,digest in spec['code_hashes'].items():assert sha(code/name)==digest
    candidates = list((WORK.parent/'input').rglob('SC203_development.bin'))
    assert len(candidates)==1 and sha(candidates[0])==spec['input_archive_sha256']
    audio = TEMP/'input';audio.mkdir(exist_ok=True)
    with zipfile.ZipFile(candidates[0]) as z:
        for row in spec['rows']:
            name = row['archive_input']
            data = z.read(name)
            assert hashlib.sha256(data).hexdigest()==row['input_sha256']
            with (audio/(row['id']+'.flac')).open('xb') as f:f.write(data)
    put(DEST/'input-verified.json',{'utc':now(),'archive_sha256':sha(candidates[0]),'sources':64,
        'all_inputs_sha256_verified':True,'no_target_audio_extracted':True})
    try:import omegaconf
    except ImportError:
        # Public dependency only; no automatic retry on network failure.
        subprocess.run([sys.executable,'-m','pip','install','--retries','0','--timeout','30','omegaconf==2.3.0'],check=True)
    checkpoint = TEMP/'pytorch_model.bin'
    session=requests.Session()
    assert all(a.max_retries.total==0 for a in session.adapters.values())
    response=session.get(spec['checkpoint_url'],stream=True,timeout=(30,120))
    put(DEST/'checkpoint-http.json',{'utc':now(),'status':response.status_code,
        'redirect_statuses':[r.status_code for r in response.history],
        'url':spec['checkpoint_url'],'automatic_retries':0})
    response.raise_for_status()
    with checkpoint.open('xb') as f:
        for chunk in response.iter_content(8*1024*1024):f.write(chunk)
    assert sha(checkpoint)==spec['checkpoint_sha256']
    package=types.ModuleType('sc203_apollo');package.__path__=[str(code/'apollo')]
    sys.modules['sc203_apollo']=package
    for name in ['base_model','apollo']:
        source=code/'apollo'/(name+'.py')
        loader=importlib.util.spec_from_file_location('sc203_apollo.'+name,source)
        module=importlib.util.module_from_spec(loader);sys.modules[loader.name]=module;loader.loader.exec_module(module)
    model=module.Apollo(sr=44100,win=20,feature_dim=256,layer=6)
    weights=torch.load(checkpoint,map_location='cpu',weights_only=False)
    assert weights['model_name']=='Apollo'
    model.load_state_dict(weights['state_dict'],strict=True)
    del weights
    model=model.to('cuda:0').eval().requires_grad_(False)
    put(DEST/'runtime.json',{'utc':now(),'python':sys.version.split()[0],'torch':torch.__version__,
        'cuda':torch.version.cuda,'gpu_count':count,'gpu_names':names,'checkpoint_sha256':sha(checkpoint),
        'versions':{n:importlib.metadata.version(n) for n in ['numpy','soundfile','huggingface-hub','omegaconf']},
        'full_file':True,'float32':True,'autocast':False,'tf32':False,'seed':15007,'metrics_computed':False,'allocator':os.environ['PYTORCH_CUDA_ALLOC_CONF']})
    wave_dir=TEMP/'waveforms';wave_dir.mkdir()
    rows=[];durations=[]
    for row in spec['rows']:
        # Respect both the session endpoint and the export reserve.
        expected=max(durations,default=90.)*1.25
        if time.monotonic()-START+expected > HARD_SECONDS-240:break
        if dt.datetime.now(dt.timezone.utc)>=dt.datetime(2026,11,9,tzinfo=dt.timezone.utc):break
        begun=time.monotonic()
        wave,sr=sf.read(audio/(row['id']+'.flac'),dtype='float32',always_2d=True)
        wave=np.ascontiguousarray(wave.T[:,:1320960]);assert sr==44100 and wave.shape==(2,1320960)
        with torch.inference_mode():
            output=model(torch.from_numpy(wave).unsqueeze(0).to('cuda:0'))[0].cpu().numpy()
        assert output.shape==wave.shape and np.isfinite(output).all()
        path=wave_dir/(row['id']+'.npy')
        with path.open('xb') as f:np.save(f,output,allow_pickle=False)
        elapsed=time.monotonic()-begun;durations.append(elapsed)
        receipt={'utc':now(),'id':row['id'],'source_id':row['source_id'],'device':'NvidiaTeslaT4',
            'waveform_file':path.name,'sha256':sha(path),'bytes':path.stat().st_size,'wall_s':elapsed}
        put(DEST/'receipts'/(row['id']+'.json'),receipt);rows.append(receipt)
        print('Apollo T4',len(rows),'/64',row['id'],round(elapsed,3),flush=True)
    with zipfile.ZipFile(DEST/'audio.zip','x',compression=zipfile.ZIP_STORED) as z:
        for row in rows:z.write(wave_dir/row['waveform_file'],row['waveform_file'])
    put(DEST/'inference-result.json',{'utc':now(),'status':'complete' if len(rows)==64 else 'partial',
        'sources':len(rows),'planned_sources':64,'rows':rows,'audio_archive_sha256':sha(DEST/'audio.zip'),
        'device':'NvidiaTeslaT4','metrics_computed':False,'test_scored':False})


def parent():
    DEST.mkdir(parents=True,exist_ok=False);TEMP.mkdir(parents=True,exist_ok=True)
    raw=TEMP/'worker.raw.log'
    with raw.open('xb') as log:
        child=subprocess.Popen([sys.executable,__file__,'--worker'],stdout=log,stderr=subprocess.STDOUT,start_new_session=True)
        try:code=child.wait(timeout=HARD_SECONDS-120)
        except subprocess.TimeoutExpired:
            os.killpg(child.pid,signal.SIGTERM)
            try:code=child.wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(child.pid,signal.SIGKILL);code=child.wait()
    (DEST/'worker.redacted.log').write_text(safe(raw.read_text(errors='replace')))
    files={str(p.relative_to(DEST)):{'sha256':sha(p),'bytes':p.stat().st_size} for p in DEST.rglob('*') if p.is_file()}
    put(DEST/'artifact-manifest.json',{'utc':now(),'files':files})
    wall=time.monotonic()-START
    put(DEST/'session.json',{'utc':now(),'wall_seconds':wall,'allocated_gpu_count_budget':2,
        'conservative_t4_hours':2*wall/3600,'hard_timeout_seconds':HARD_SECONDS,'worker_returncode':code,
        'internet_enabled':True,'input_hash_required':True,'private_kernel_required':True})
    print(json.dumps({'worker_returncode':code,'wall_seconds':wall,'result':'sc203-v15-apollo-t4'}))


if __name__=='__main__':
    if '--worker' in sys.argv:
        try:worker()
        except BaseException as error:
            put(DEST/'failure.json',{'utc':now(),'type':type(error).__name__,'message':safe(str(error))})
            raise
    else:parent()
