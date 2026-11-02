import numpy as np
from msr_lab.order import reversed_orders


class Store:
    def __init__(self):
        self.calls = []
    def load(self, name):
        pass
    def run(self, name, data):
        self.calls.append(name)
        return data + {'denoise': 1, 'dereverb': 2, 'vox_mss': 3}[name]


def test_reversed_graphs_use_the_correct_input_and_order():
    store = Store(); mix = np.ones((2, 128)); base = mix + 3
    pred, stages = reversed_orders(store, mix, base)
    np.testing.assert_array_equal(pred['denoise_after'], mix + 4)
    np.testing.assert_array_equal(pred['dereverb_before'], mix + 5)
    np.testing.assert_array_equal(pred['reverse_full'], mix + 6)
    assert store.calls == ['denoise', 'dereverb', 'vox_mss', 'denoise']
    assert len(stages) == 4 and all(r['seconds'] >= 0 for r in stages)
