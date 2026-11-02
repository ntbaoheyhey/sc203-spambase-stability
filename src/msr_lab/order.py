"""Three reversed-order graphs; published weights and guard unchanged."""
import time
from .models import dereverb_with_guard


def reversed_orders(store, mixture, base):
    predictions, stages = {}, []
    def stage(name, model, data, guard=False):
        store.load(model)
        start = time.perf_counter()
        output, activated = dereverb_with_guard(store, data) if guard else (store.run(model, data), False)
        stages.append({'stage': name, 'model': model, 'seconds': time.perf_counter() - start,
                       'guard_triggered': activated})
        return output
    predictions['denoise_after'] = stage('D_after_S', 'denoise', base)
    restored_mix = stage('R_before_S', 'dereverb', mixture, guard=True)
    predictions['dereverb_before'] = stage('S_after_R', 'vox_mss', restored_mix)
    predictions['reverse_full'] = stage('D_after_SR', 'denoise', predictions['dereverb_before'])
    return predictions, stages
